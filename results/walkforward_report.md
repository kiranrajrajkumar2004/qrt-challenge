# Walk-forward: picked on 600-day windows, scored on the folds

Rule 3 (8 Dec): each fold is picked on the 600 days ending 20 days before it, then scored. Sealed block closed. Nothing frozen.

## Summary

- **Pick: V1** (the pick rule, applied mechanically). No book beat sign(RET_1) in 3 of the 4 folds.
- Accuracy over the 813 fold days, all groups: V1 51.18%; V2 51.17%; V3 50.87%; V4 50.49%; always 1 50.74%.
- Folds where a book's mean daily P&L beat sign(RET_1)'s: V2 1 of 4; V3 1 of 4; V4 1 of 4. Pooled t against sign(RET_1): V2 -0.36; V3 -1.85; V4 -2.91.
- V1 on the fold days: halves pass (Sharpe 1.85 in folds 0-1, 3.33 in folds 2-3); gates 7/7.
- V3's members in all 4 windows: none; 7 others came and went.

## What ran

- 4 windows. Each: 570 solo tries, 25 written-pair tries, 2,000 sweep tries, then the books V2-V4. V1 is sign(RET_1), no picking. 9.7 min.
- Scored on the 813 fold days (211,868 rows). Every number below is out of sample unless it says "in the window".

## The windows

| fold | window (time) | dates | groups with their own members | solo passes (all/1/2/3/4) | pairs passing (written + sweep) | members V2 / V3 / V4 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 596-1195 | 613 | 2, 3, 4 | 0/0/2/2/1 | 0 + 2 | 1 / 3 / 3 |
| 1 | 796-1395 | 608 | 2, 3, 4 | 2/2/6/0/0 | 0 + 1 | 1 / 1 / 2 |
| 2 | 996-1595 | 610 | 1, 2, 3, 4 | 0/1/0/0/0 | 0 + 3 | 2 / 2 / 1 |
| 3 | 1196-1795 | 610 | 1, 2, 3, 4 | 1/3/2/0/4 | 1 + 2 | 1 / 3 / 4 |

- Solo passes count families that may join the book (a preset idea counts once, as its z-score).

## Out of sample, all groups

**Accuracy %**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 51.24 | 50.51 | 51.78 | 51.18 | 51.18 |
| V2 | 51.14 | 51.44 | 51.16 | 50.92 | 51.17 |
| V3 | 50.67 | 51.44 | 51.16 | 50.20 | 50.87 |
| V4 | 50.32 | 50.41 | 51.69 | 49.54 | 50.49 |
| always 1 | 50.98 | 51.51 | 50.23 | 50.22 | 50.74 |

**Sharpe (annualised)**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 2.74 | 0.98 | 3.67 | 2.97 | 2.58 |
| V2 | 2.74 | 3.08 | 3.03 | 2.49 | 2.84 |
| V3 | 1.74 | 3.08 | 3.03 | 0.70 | 2.20 |
| V4 | 0.58 | 1.02 | 3.55 | -0.96 | 1.19 |
| always 1 | 1.45 | 1.98 | 0.63 | 0.23 | 1.09 |

**t against always 1**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V1 | 0.50 | -0.82 | 1.79 | 1.49 | 1.54 |
| V2 | 0.60 | 0.26 | 1.54 | 1.78 | 2.22 |
| V3 | -0.39 | 0.26 | 1.54 | 0.16 | 0.80 |
| V4 | -1.04 | -0.91 | 3.09 | -0.61 | -0.25 |
| always 1 | - | - | - | - | - |

**t against V1, sign(RET_1)**

| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |
| --- | --- | --- | --- | --- | --- |
| V2 | -0.30 | 1.56 | -1.65 | -0.83 | -0.36 |
| V3 | -1.38 | 1.56 | -1.65 | -2.64 | -1.85 |
| V4 | -1.77 | -0.20 | 0.00 | -4.60 | -2.91 |
| always 1 | -0.50 | 0.82 | -1.79 | -1.49 | -1.54 |

- A dash in a t column: the same calls as the yardstick on every day there, so nothing to test.

## Out of sample, by group

**Group 1**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.28 | 51.01 | 53.41 | 53.95 | 52.41 | 2.48 | 3.05 | - |
| V2 | 50.64 | 51.53 | 51.38 | 52.70 | 51.56 | 2.04 | 3.21 | -2.01 |
| V3 | 50.64 | 51.53 | 51.38 | 49.25 | 50.70 | 1.05 | 1.42 | -3.72 |
| V4 | 49.63 | 50.17 | 53.41 | 49.27 | 50.61 | 0.72 | 1.10 | -3.89 |
| always 1 | 49.63 | 51.72 | 47.64 | 50.25 | 49.81 | -0.17 | - | -3.05 |

**Group 2**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.90 | 49.78 | 51.24 | 51.20 | 51.03 | 1.27 | -0.37 | - |
| V2 | 52.22 | 50.53 | 50.58 | 51.14 | 51.12 | 1.61 | -0.36 | 0.26 |
| V3 | 52.22 | 50.53 | 50.58 | 51.14 | 51.12 | 1.61 | -0.36 | 0.26 |
| V4 | 51.90 | 50.39 | 51.01 | 49.44 | 50.69 | 0.86 | -0.99 | -0.77 |
| always 1 | 51.82 | 51.18 | 51.01 | 51.07 | 51.27 | 1.41 | - | 0.37 |

**Group 3**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 50.73 | 49.61 | 49.84 | 47.96 | 49.54 | -0.59 | -2.32 | - |
| V2 | 50.98 | 50.66 | 50.41 | 48.76 | 50.21 | 0.33 | -2.07 | 1.88 |
| V3 | 50.73 | 50.66 | 50.41 | 48.76 | 50.14 | 0.22 | -1.96 | 1.85 |
| V4 | 50.73 | 49.56 | 51.38 | 47.96 | 49.92 | -0.11 | -2.06 | 1.04 |
| always 1 | 51.85 | 50.81 | 51.38 | 50.24 | 51.07 | 1.28 | - | 2.32 |

**Group 4**

| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 51.03 | 51.76 | 52.75 | 51.64 | 51.79 | 2.03 | 1.43 | - |
| V2 | 50.70 | 53.18 | 52.40 | 51.10 | 51.83 | 2.20 | 2.73 | 0.08 |
| V3 | 48.99 | 53.18 | 52.40 | 51.77 | 51.57 | 2.04 | 1.44 | -0.52 |
| V4 | 48.95 | 51.63 | 50.90 | 51.64 | 50.76 | 1.01 | -0.04 | -2.24 |
| always 1 | 50.59 | 52.41 | 50.90 | 49.26 | 50.79 | 0.84 | - | -1.43 |

## The pick rule, applied mechanically

| version | folds where its mean daily P&L beats V1's | count | kept (3+) | pooled t vs V1 | members (4 windows) |
| --- | --- | --- | --- | --- | --- |
| V2 | 1 | 1 | no | -0.36 | 5 |
| V3 | 1 | 1 | no | -1.85 | 9 |
| V4 | 2 | 1 | no | -2.91 | 10 |

- **Pick: V1.** No version beat V1 in 3 of the 4 folds, so the rule falls back to V1.

## V1 on the out-of-sample days: halves and break-it

- Halves (folds 0-1 against folds 2-3): Sharpe 1.85 and 3.33: pass.
- Gates on the 813 days: 7/7. 1 calls: 51.1% of rows.
- Break-it: V1 is one rule (sign(RET_1)), so there is no member to remove.

## Each window's book

**V2**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| f12 if f22 in its top half (all groups) |  |  | mom (#1) | mom (#1) |
| f15 if f22 in its top half (all groups) | mom (#1) | mom (#1) |  |  |
| f15 if f14_k3 in its top half (all groups) |  |  | mom (#2) |  |

- In all 4 windows: none.
- In 1-3 windows: f12 if f22 in its top half (all groups), f15 if f14_k3 in its top half (all groups), f15 if f22 in its top half (all groups).

**V3**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| f12 if f22 in its top half (all groups) |  |  | mom (#1) | mom (#1) |
| f15 if f22 in its top half (all groups) | mom (#1) | mom (#1) |  |  |
| P5: f09 x f22 (group 1) |  |  |  | mom k3 (#2) |
| f11 (group 4) | mom k20 (#3) |  |  |  |
| f15 (group 3) | mom (#2) |  |  |  |
| f15 (group 4) |  |  |  | mom (#3) |
| f15 if f14_k3 in its top half (all groups) |  |  | mom (#2) |  |

- In all 4 windows: none.
- In 1-3 windows: P5: f09 x f22 (group 1), f11 (group 4), f12 if f22 in its top half (all groups), f15 (group 3), f15 (group 4), f15 if f14_k3 in its top half (all groups), f15 if f22 in its top half (all groups).

**V4**

| member | fold 0 | fold 1 | fold 2 | fold 3 |
| --- | --- | --- | --- | --- |
| P5: f09 x f22 (group 1) |  |  |  | mom k3 (#2) |
| f08 (group 2) |  |  |  | mom k20 (#4) |
| f11 (group 2) |  | mom k20 (#2) |  |  |
| f11 (group 4) | mom k20 (#3) |  |  |  |
| f12 (all groups) |  |  |  | mom (#1) |
| f12 (group 1) |  |  | mom (#1) |  |
| f12 (group 2) | mom (#2) |  |  |  |
| f15 (all groups) |  | mom (#1) |  |  |
| f15 (group 3) | mom (#1) |  |  |  |
| f16 (group 2) |  |  |  | mom k3 (#3) |

- In all 4 windows: none.
- In 1-3 windows: P5: f09 x f22 (group 1), f08 (group 2), f11 (group 2), f11 (group 4), f12 (all groups), f12 (group 1), f12 (group 2), f15 (all groups), f15 (group 3), f16 (group 2).

- Cells: direction (mom/rev), lookback, and the order it joined (#1 = first in = strongest).

## Inside the windows (in sample, for the record)

| fold | version | candidates | members | Sharpe in the window | gates | DSR | PBO |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | V2 | 2 | 1 | 5.50 | 6/7 | 0.644 | 0.99 |
| 0 | V3 | 7 | 3 | 6.30 | 7/7 | 0.935 | 0.00 |
| 0 | V4 | 5 | 3 | 5.28 | 7/7 | 0.514 | 0.59 |
| 1 | V2 | 3 | 1 | 4.00 | 6/7 | 0.702 | 0.00 |
| 1 | V3 | 9 | 1 | 4.00 | 6/7 | 0.702 | 0.00 |
| 1 | V4 | 8 | 2 | 3.43 | 7/7 | 0.367 | 0.03 |
| 2 | V2 | 3 | 2 | 4.43 | 6/7 | 0.983 | 0.73 |
| 2 | V3 | 4 | 2 | 4.43 | 6/7 | 0.983 | 0.27 |
| 2 | V4 | 1 | 1 | 2.03 | 6/7 | 0.060 | - |
| 3 | V2 | 3 | 1 | 3.81 | 6/7 | 0.720 | 0.43 |
| 3 | V3 | 13 | 3 | 4.24 | 7/7 | 0.899 | 0.00 |
| 3 | V4 | 11 | 4 | 3.10 | 7/7 | 0.309 | 0.48 |

- DSR is against every try of steps 2-3 in that window; PBO over that version's candidates.
- Follow-through (22) is measured on the same window's targets, so its in-window numbers are in sample by construction; only the fold scores test it.

## Choices made before the run (DEFAULT in the code)

- 60/40: a row counts as voted on when its vote is not 0 (no reading, or exactly 0.5, is left out).
- A group is present in a window block when it has rows on at least half of the block's dates (group 1 has 5 dates in block 0 of fold 1's window: not present).
- The all-presets gate also applies to sweep pairs of features 4 and 13 (all three presets' pairs must join, in one direction; only the z-score pair joins the book).
- Follow-through: Pearson correlation; fewer than 3 window rows -> the group's value; its fakes swap it between allocations in the same group.
- A flip pair (P2, P5) counts only rows where it has a reading.
- Ties in the pick rule after members: the simpler version (V2, then V4, then V3).

Files: results/walkforward_scores.csv, walkforward_pick.csv, walkforward_gates.csv, walkforward_books.csv, walkforward_joining.csv, walkforward_windows.csv, walkforward_solo.csv, walkforward_pairs.csv, walkforward_follow_through.csv, walkforward_daily.csv
