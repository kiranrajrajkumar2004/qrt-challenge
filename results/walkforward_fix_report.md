# Walk-forward with the 8 Dec fixes: picked on 600-day windows, scored on the folds

Rule 3: each fold is picked on the 600 days ending 20 days before it, then scored. Same versions and pick rule as the first run. Sealed block closed. Nothing frozen.

## Summary

- **Pick: V1** (the pick rule, applied mechanically). No book beat sign(RET_1) in 3 of the 4 folds.
- Accuracy over the 813 fold days, all groups: V1 51.18%; V2 51.13%; V3 51.04%; V4 51.04%; always 1 50.74%.
- Folds where a book's mean daily P&L beat sign(RET_1)'s: V2 0 of 4; V3 0 of 4; V4 0 of 4. Pooled t against sign(RET_1): V2 -0.63; V3 -1.29; V4 -1.29.
- Share of 1 calls on the fold days: V1 51.1%; V2 50.7%; V3 50.0%; V4 50.0%. Correlation with always 1 (daily P&L): V1 0.04; V2 0.03; V3 0.01; V4 0.01.
- Folds that used their window's book (the rest used V1: no members, or the book failed its window gates): V2 2 of 4; V3 2 of 4; V4 2 of 4.
- V1 on the fold days: halves pass (Sharpe 1.85 in folds 0-1, 3.33 in folds 2-3); gates 7/7.
- V3's members used in all 4 folds: none; 5 others came and went.

## What changed since the first run (fixes written into CLAUDE.md before this run)

1. Follow-through (22) inside a window: each 200-day block uses 22 measured on the other two blocks. The fold uses 22 measured on the whole window.
2. Rows where every book member is silent call sign(RET_1), not 1, in the window and on the fold. A book with no members is exactly V1.
3. The whole book must pass the member gates inside its window (60/40 and low beta included), or the fold uses V1.

## What ran

- 4 windows. Each: 570 solo tries, 25 written-pair tries, 2,000 sweep tries, then the books V2-V4. V1 is sign(RET_1), no picking. 9.3 min.
- Scored on the 813 fold days (211,868 rows). Every number below is out of sample unless it says "in the window".

## The windows

| fold | window (time) | dates | groups with their own members | solo passes (all/1/2/3/4) | pairs passing (written + sweep) | fold called by: V2 / V3 / V4 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 596-1195 | 613 | 2, 3, 4 | 0/0/2/2/1 | 0 + 0 | V1 (no members) / V1 (failed: halves) / V1 (failed: halves) |
| 1 | 796-1395 | 608 | 2, 3, 4 | 2/2/6/0/0 | 0 + 0 | book (1) / book (2) / book (2) |
| 2 | 996-1595 | 610 | 1, 2, 3, 4 | 0/1/0/0/0 | 0 + 1 | V1 (failed: halves; zero_calls_right) / V1 (failed: halves; zero_calls_right) / V1 (failed: halves) |
| 3 | 1196-1795 | 610 | 1, 2, 3, 4 | 1/3/2/0/4 | 0 + 0 | book (1) / book (3) / book (3) |

- Solo passes count families that may join the book (a preset idea counts once, as its z-score).
- "book (n)": the fold used the window's book of n members. "V1 (...)": it used sign(RET_1), because the book had no members or failed the gates named.

## Out of sample, all groups

**Accuracy %**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 51.24 | 50.51 | 51.78 | 51.18 | 51.18 |
| V2 | 51.24 | 50.32 | 51.78 | 51.18 | 51.13 |
| V3 | 51.24 | 50.41 | 51.78 | 50.74 | 51.04 |
| V4 | 51.24 | 50.41 | 51.78 | 50.74 | 51.04 |
| always 1 | 50.98 | 51.51 | 50.23 | 50.22 | 50.74 |

**Sharpe (annualised)**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 2.74 | 0.98 | 3.67 | 2.97 | 2.58 |
| V2 | 2.74 | 0.81 | 3.67 | 2.97 | 2.59 |
| V3 | 2.74 | 1.02 | 3.67 | 2.08 | 2.41 |
| V4 | 2.74 | 1.02 | 3.67 | 2.08 | 2.41 |
| always 1 | 1.45 | 1.98 | 0.63 | 0.23 | 1.09 |

**t against always 1**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 0.50 | -0.82 | 1.79 | 1.49 | 1.54 |
| V2 | 0.50 | -1.03 | 1.79 | 1.49 | 1.46 |
| V3 | 0.50 | -0.91 | 1.79 | 0.96 | 1.25 |
| V4 | 0.50 | -0.91 | 1.79 | 0.96 | 1.25 |
| always 1 | - | - | - | - | - |

**t against V1, sign(RET_1)**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V2 | - | -0.62 | - | - | -0.63 |
| V3 | - | -0.20 | - | -1.50 | -1.29 |
| V4 | - | -0.20 | - | -1.50 | -1.29 |
| always 1 | -0.50 | 0.82 | -1.79 | -1.49 | -1.54 |

- A dash in a t column: the same calls as the yardstick on every day there, so nothing to test.

**Share of 1 calls %**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 51.5 | 51.5 | 50.9 | 50.5 | 51.1 |
| V2 | 51.5 | 50.0 | 50.9 | 50.5 | 50.7 |
| V3 | 51.5 | 50.4 | 50.9 | 47.3 | 50.0 |
| V4 | 51.5 | 50.4 | 50.9 | 47.3 | 50.0 |
| always 1 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

**Correlation with always 1 (daily P&L)**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 0.14 | 0.13 | -0.03 | -0.07 | 0.04 |
| V2 | 0.14 | 0.09 | -0.03 | -0.07 | 0.03 |
| V3 | 0.14 | 0.11 | -0.03 | -0.17 | 0.01 |
| V4 | 0.14 | 0.11 | -0.03 | -0.17 | 0.01 |
| always 1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

- The low-beta gate wants this correlation under 0.4; the 60/40 rule wants 1 calls between 40% and 60%.

## Out of sample, by group

**Group 1**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 | 1 calls % | corr always 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.28 | 51.01 | 53.41 | 53.95 | 52.41 | 2.48 | 3.05 | - | 50.4 | -0.02 |
| V2 | 51.28 | 50.17 | 53.41 | 53.95 | 52.20 | 2.33 | 2.83 | -1.75 | 50.0 | -0.03 |
| V3 | 51.28 | 50.17 | 53.41 | 53.95 | 52.20 | 2.33 | 2.83 | -1.75 | 50.0 | -0.03 |
| V4 | 51.28 | 50.17 | 53.41 | 53.95 | 52.20 | 2.33 | 2.83 | -1.75 | 50.0 | -0.03 |
| always 1 | 49.63 | 51.72 | 47.64 | 50.25 | 49.81 | -0.17 | - | -3.05 | 100.0 | 1.00 |

**Group 2**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 | 1 calls % | corr always 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.90 | 49.78 | 51.24 | 51.20 | 51.03 | 1.27 | -0.37 | - | 52.4 | 0.12 |
| V2 | 51.90 | 50.02 | 51.24 | 51.20 | 51.09 | 1.40 | -0.28 | 0.53 | 52.0 | 0.10 |
| V3 | 51.90 | 50.39 | 51.24 | 49.44 | 50.75 | 0.96 | -0.79 | -0.95 | 49.2 | 0.05 |
| V4 | 51.90 | 50.39 | 51.24 | 49.44 | 50.75 | 0.96 | -0.79 | -0.95 | 49.2 | 0.05 |
| always 1 | 51.82 | 51.18 | 51.01 | 51.07 | 51.27 | 1.41 | - | 0.37 | 100.0 | 1.00 |

**Group 3**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 | 1 calls % | corr always 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 50.73 | 49.61 | 49.84 | 47.96 | 49.54 | -0.59 | -2.32 | - | 50.4 | -0.04 |
| V2 | 50.73 | 49.56 | 49.84 | 47.96 | 49.53 | -0.62 | -2.34 | -0.15 | 50.3 | -0.05 |
| V3 | 50.73 | 49.56 | 49.84 | 47.96 | 49.53 | -0.62 | -2.34 | -0.15 | 50.3 | -0.05 |
| V4 | 50.73 | 49.56 | 49.84 | 47.96 | 49.53 | -0.62 | -2.34 | -0.15 | 50.3 | -0.05 |
| always 1 | 51.85 | 50.81 | 51.38 | 50.24 | 51.07 | 1.28 | - | 2.32 | 100.0 | 1.00 |

**Group 4**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 | 1 calls % | corr always 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.03 | 51.76 | 52.75 | 51.64 | 51.79 | 2.03 | 1.43 | - | 51.3 | 0.10 |
| V2 | 51.03 | 51.63 | 52.75 | 51.64 | 51.76 | 2.08 | 1.40 | -0.28 | 50.7 | 0.09 |
| V3 | 51.03 | 51.63 | 52.75 | 51.64 | 51.76 | 2.08 | 1.40 | -0.28 | 50.7 | 0.09 |
| V4 | 51.03 | 51.63 | 52.75 | 51.64 | 51.76 | 2.08 | 1.40 | -0.28 | 50.7 | 0.09 |
| always 1 | 50.59 | 52.41 | 50.90 | 49.26 | 50.79 | 0.84 | - | -1.43 | 100.0 | 1.00 |

## The pick rule, applied mechanically

| version | folds where its mean daily P&L beats V1's | count | kept (3+) | pooled t vs V1 | members (4 windows) |
| --- | --- | --- | --- | --- | --- |
| V2 | - | 0 | no | -0.63 | 2 |
| V3 | - | 0 | no | -1.29 | 5 |
| V4 | - | 0 | no | -1.29 | 5 |

- Members count only the books the folds used.
- **Pick: V1.** No version beat V1 in 3 of the 4 folds, so the rule falls back to V1.

## V1 on the out-of-sample days: halves and break-it

- Halves (folds 0-1 against folds 2-3): Sharpe 1.85 and 3.33: pass.
- Gates on the 813 days: 7/7. 1 calls: 51.1% of rows; correlation with always 1: 0.04.
- Break-it: V1 is one rule (sign(RET_1)), so there is no member to remove.

## Each window's book

**V2**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| **the fold used** | V1 (no members) | book (1) | V1 (failed: halves; zero_calls_right) | book (1) |
| f12 (all groups) |  |  |  | mom (#1) |
| f15 (all groups) |  | mom (#1) |  |  |
| f15 if f14_k3 in its top half (all groups) |  |  | mom (#1) |  |

- Picked in all 4 windows: none.
- Picked in 1-3 windows: f12 (all groups), f15 (all groups), f15 if f14_k3 in its top half (all groups).

**V3**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| **the fold used** | V1 (failed: halves) | book (2) | V1 (failed: halves; zero_calls_right) | book (3) |
| f08 (group 2) |  |  |  | mom k20 (#3) |
| f11 (group 2) |  | mom k20 (#2) |  |  |
| f12 (all groups) |  |  |  | mom (#1) |
| f15 (all groups) |  | mom (#1) |  |  |
| f15 (group 3) | mom (#1) |  |  |  |
| f15 if f14_k3 in its top half (all groups) |  |  | mom (#1) |  |
| f16 (group 2) |  |  |  | mom k3 (#2) |

- Picked in all 4 windows: none.
- Picked in 1-3 windows: f08 (group 2), f11 (group 2), f12 (all groups), f15 (all groups), f15 (group 3), f15 if f14_k3 in its top half (all groups), f16 (group 2).

**V4**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| **the fold used** | V1 (failed: halves) | book (2) | V1 (failed: halves) | book (3) |
| f08 (group 2) |  |  |  | mom k20 (#3) |
| f11 (group 2) |  | mom k20 (#2) |  |  |
| f12 (all groups) |  |  |  | mom (#1) |
| f12 (group 1) |  |  | mom (#1) |  |
| f15 (all groups) |  | mom (#1) |  |  |
| f15 (group 3) | mom (#1) |  |  |  |
| f16 (group 2) |  |  |  | mom k3 (#2) |

- Picked in all 4 windows: none.
- Picked in 1-3 windows: f08 (group 2), f11 (group 2), f12 (all groups), f12 (group 1), f15 (all groups), f15 (group 3), f16 (group 2).

- Cells: direction (mom/rev), lookback, and the order it joined (#1 = first in = strongest). A window's members are listed even when its book failed the gates and the fold used V1.

## Inside the windows (in sample, for the record)

| fold | version | candidates | members | Sharpe in the window | 1 calls % | corr always 1 | book gates | failed | fold uses | DSR | PBO |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | V2 | 0 | 0 | 5.32 | 51.1 | 0.12 | 7/8 | no members | V1 | - | - |
| 0 | V3 | 5 | 1 | 5.39 | 50.9 | 0.13 | 7/8 | halves | V1 | 0.601 | 0.59 |
| 0 | V4 | 5 | 1 | 5.39 | 50.9 | 0.13 | 7/8 | halves | V1 | 0.601 | 0.59 |
| 1 | V2 | 2 | 1 | 3.20 | 50.0 | 0.03 | 8/8 | - | book | 0.256 | 0.62 |
| 1 | V3 | 8 | 2 | 3.43 | 50.3 | 0.05 | 8/8 | - | book | 0.379 | 0.03 |
| 1 | V4 | 8 | 2 | 3.43 | 50.3 | 0.05 | 8/8 | - | book | 0.379 | 0.03 |
| 2 | V2 | 1 | 1 | 2.56 | 51.2 | 0.12 | 6/8 | halves; zero_calls_right | V1 | 0.260 | - |
| 2 | V3 | 2 | 1 | 2.56 | 51.2 | 0.12 | 6/8 | halves; zero_calls_right | V1 | 0.260 | 0.00 |
| 2 | V4 | 1 | 1 | 2.64 | 51.4 | 0.12 | 7/8 | halves | V1 | 0.302 | - |
| 3 | V2 | 1 | 1 | 2.63 | 51.5 | 0.08 | 8/8 | - | book | 0.129 | - |
| 3 | V3 | 10 | 3 | 2.87 | 52.1 | 0.11 | 8/8 | - | book | 0.219 | 0.38 |
| 3 | V4 | 10 | 3 | 2.87 | 52.1 | 0.11 | 8/8 | - | book | 0.219 | 0.38 |

- The book gates are the member gates inside the window (fix 3); the book calls every row, with sign(RET_1) where all members are silent (fix 2).
- DSR is against every try of steps 2-3 in that window; PBO over that version's candidates.
- Follow-through (22) inside a window is measured on the other two blocks (fix 1), so a pair using it is not judged on the targets that measured it.

## Choices made before the run (DEFAULT in the code)

- 60/40: a row counts as voted on when its vote is not 0 (no reading, or exactly 0.5, is left out).
- A group is present in a window block when it has rows on at least half of the block's dates (group 1 has 5 dates in block 0 of fold 1's window: not present).
- The all-presets gate also applies to sweep pairs of features 4 and 13 (all three presets' pairs must join, in one direction; only the z-score pair joins the book).
- Follow-through: Pearson correlation; fewer than 3 rows -> the group's value; its fakes swap it between allocations in the same group. Fix 1: n counts the rows in the two measuring blocks; the 600 stays.
- A flip pair (P2, P5) counts only rows where it has a reading.
- Fix 2: a member is silent on a row when its vote is 0 (no reading, or exactly 0.5). The best candidate still starts the book.
- Fix 3: the book gates are the eight member gates inside the window, with 60/40 over every row. A window that used V1 counts 0 members in the pick rule's tie-break.
- Break-it removes the first member of each book a fold used; the rest keeps sign(RET_1) on silent rows and is not re-checked in its window.
- Ties in the pick rule after members: the simpler version (V2, then V4, then V3).

Files: results/walkforward_fix_scores.csv, walkforward_fix_pick.csv, walkforward_fix_gates.csv, walkforward_fix_books.csv, walkforward_fix_joining.csv, walkforward_fix_windows.csv, walkforward_fix_solo.csv, walkforward_fix_pairs.csv, walkforward_fix_follow_through.csv, walkforward_fix_daily.csv. The first run's files (results/walkforward_*.csv, walkforward_report.md) are unchanged.
