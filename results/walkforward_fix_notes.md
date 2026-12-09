# Walk-forward fix notes (9 Dec, written after the rerun)

Three conclusions Kiran asked to keep. They came after the rerun: none of them changes a rule, the code or the pick (V1). Written by hand from committed files: the rerun's `results/walkforward_fix_*.csv` and `walkforward_fix_report.md`, and the first run's `results/walkforward_*.csv` and `walkforward_notes.md`.

## 1. No follow-through pair passed

- Each window tried 205 pairs that use follow-through (22): P5 (9 × 22) for all groups and for each group (5 tries), and 200 sweep pairs with 22 as the conditioner. Both runs made the same tries.

| window of fold | first run: passed the pair test | first run: could join a book | rerun: passed the pair test | rerun: could join a book |
| --- | --- | --- | --- | --- |
| 0 | 4 | 2 | 0 | 0 |
| 1 | 3 | 1 | 0 | 0 |
| 2 | 2 | 2 | 0 | 0 |
| 3 | 5 | 3 | 0 | 0 |

- In the first run, a follow-through pair came first in V2 and V3 in every window. Once 22 was measured on the window's other two blocks (fix 1), none passed.
- Other pairs in the rerun: 3 passed the pair test, and only one could join a book: f15 if f14_k3 is in its top half (all groups, fold 2's window). The other two, f13's percentile-rank version if f17 is in its bottom half (fold 1's and fold 3's windows), failed the all-presets gate.
- "Passed the pair test" is the `joins` column of `walkforward_pairs.csv` (first run) and `walkforward_fix_pairs.csv` (rerun). "Could join a book" is `joins_book`: the all-presets gate applied, and only the z-score version of features 4 and 13.

## 2. V2's link to always 1 fell from 0.64 to 0.03

- On the 813 fold days, the correlation of V2's daily P&L with always 1's went from 0.64 (first run, note 2 of `walkforward_notes.md`) to 0.03. Its share of 1 calls went from 73% to 50.7%.
- In the first run, rows where every member was silent called 1, which mixed always 1 into V2. Fix 2 makes those rows call sign(RET_1).
- This time V2 differs from V1 only in fold 1. Folds 0 and 2 used V1, and fold 3's book was the streak (f12) alone, which makes the same calls as sign(RET_1). In fold 1, V2's correlation with always 1 is 0.09 (V1: 0.13).

## 3. Why V3 and V4 came out the same

- V4 is V3 without the sweep pairs.
- The only sweep pair in any book was f15 if f14_k3 is in its top half (all groups), in fold 2's window, in V2 and V3. Those books failed their window gates (halves and zero_calls_right). V4's book there (f12, group 1) failed halves. So fold 2 used V1 in every version.
- In the other three windows, V3 and V4 had the same books, so they made the same calls on all 813 fold days.
