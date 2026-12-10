# Restart step 1, singles: notes (10 Dec, written after the run)

What `results/screen_report.md` shows, in short. Every number comes from it or from `results/screen_singles.csv`.
- Dev only, from day 0; the sealed block stays closed.
- The rules are in CLAUDE.md, "Restart", step 1.
- The tail edge is the share of rows going up tomorrow in a series' top bucket (of 10), minus the share in its bottom bucket, in points.

## The count
- 80 series (features 1–21 and 23–37, each variant and lookback) were screened shared and in each group: 400 tries, each against 100 random copies.
- 163 tries passed. After the rule for 4 and 13, 130 go on to step 2:

| group set | going on | momentum | reversal |
| --- | --- | --- | --- |
| shared | 32 | 32 | 0 |
| group 1 | 36 | 36 | 0 |
| group 2 | 28 | 28 | 0 |
| group 3 | 8 | 3 | 5 |
| group 4 | 26 | 25 | 1 |

## Shared: all momentum
- **Today's move, in its various forms, is strongest:**
  - 23 (+8.7 points), 13z (+7.9 at 10 and 20 days), 24 (+7.6), 29 (+7.5) and 15 (+7.1).
- **Longer trends and counts come next:**
  - 33, trend agreement (+4.9);
  - 10, the t-stat trend (+4.5 at 20 days);
  - 16, rank in the group (+4.1);
  - 11, up days (+4.1);
  - 35, the last real move (+3.8);
  - 32, the volume-weighted trend (+3.7);
  - 9 (+3.6).
- **The group and the market, smaller:**
  - 3a, group breadth (+3.0);
  - 1, group today (+2.9);
  - 4z (+2.9);
  - 8 at k = 1, market today (+2.8);
  - 28, the fast half (+2.7).
  - 12, the streak (+2.8), and 34, the biggest recent move (+2.9), also pass.
- **Every shared edge is biggest in the first third and smaller later.** For 23: +16.6, +8.0, +6.1.

## Group 3 is different
- Its own momentum died in the last third, so nothing built on today's own move passes there. For 23 the thirds read +16.4, +10.6, −0.4, and 13z, 15, 24 and 29 look the same.
- What passes in group 3 instead:
  - **Group 1's move today** (27, h1): +5.7, and +7.1 in the last third. Group 1 leads group 3 by a day. It beat 98 of 100 copies, close to the bar.
  - **The market's move today** (8, k = 1): +3.9, and +6.6 in the last third.
  - **Flow reverses:**
    - Yesterday's flow (18, at 3, 5 and 20 days): −1.4 to −1.5.
    - Today's flow (30, at 5 days): −2.7, and −5.1 in the last third.
    - When a group 3 strategy traded more than usual, tomorrow tends to go down.
  - **The market's 20-day move reverses** (8, k = 20): −2.8.
  - The last real move (35): +3.8, but only +0.1 in the last third.
- Group 4 also has one flow reversal (18 at 3 days).

## The new features (23–37)
- **Going on in most group sets:** 23, 24, 29, 32, 33 and 35.
- **In some:**
  - 34: shared, groups 1 and 2;
  - 28: shared and group 1;
  - 27 (group 1's move): group 3 only;
  - 30 (today's flow, reversal): group 3 only.
- **Passing nowhere:** 27 from groups 2, 3 and 4, and 36 (skew).
- 25, 26, 31 and 37 are conditioners, so they are tested with the pairs and the sweep.

## Features 4 and 13
- 13 passes with all three presets shared and in groups 1, 2 and 4.
- 4 passes shared and in group 1.
- Only their z-score columns go on.

## What it means
- **Passing the screen only says there is information.** Most of it is the momentum `sign(RET_1)` already uses.
- **Step 2 asks the real question:** does any setting beat `sign(RET_1)` on the rows it votes on?
- **The candidates most unlike `sign(RET_1)`:**
  - group 3's lead from group 1, and its flow reversals;
  - the longer trends (9, 10, 11 and 16 at 10–20 days);
  - trend agreement (33);
  - the group and market moves (1, 3a, 4z, 8 and 28).
