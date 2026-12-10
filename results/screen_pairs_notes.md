# Restart step 1, pairs and the sweep: notes (10 Dec, written after the runs)

What `results/screen_pairs_report.md` shows, in short, and how it compares with `results/screen_pairs_literal_report.md`. Every number comes from those reports, their CSVs, or (last section) `results/sv1_presence_report.md`.
- Dev only, from day 0; the sealed block stays closed.
- **Tail edge:** the share of rows going up tomorrow in a series' top bucket (of 10), minus the share in its bottom bucket, in points.
- **Gain:** the pair's |tail edge| minus its feature's |tail edge| alone.

## How we got here
- **First run:** the 26 written tries per group set and the sweep. Four choices came out of a 3-copy plumbing run, made before the full run.
- **Kiran, 10 Dec:**
  - add the report-day conditioners 38 and 39;
  - standardize the sweep's bar;
  - a pair must beat its feature alone;
  - choices 1 and 2 are "a bit iffy".
- **This rerun:** 38 and 39 are in, with the standardized bar. A second run turns choices 1 and 2 off (`--move-missing --alone-all-rows`, the "literal" files) to show what they change.

## Written pairs: 5 of 130 pass, none for its written reason (the same with or without choices 1 and 2)

| pair | where | what passed | edge (alone) |
| --- | --- | --- | --- |
| P4 at 20 days | shared | the group's 20-day move, in calm stretches, **reverses** | −2.4 (−0.5) |
| P4 at 5 days | group 3 | the same at 5 days | −3.4 (−1.2) |
| P1 | group 1 | today against the group, high-beta half: **momentum**, stronger | +7.6 (+6.4) |
| P3 at 5 and 10 days | group 3 | the trend rank, slow half: **reverses** | −4.3 and −4.0 (−1.3 and +0.7) |

- The reasons said momentum for P4 and P3 and reversal for P1: the data says the opposite.
- **The flip pairs all fail** (P2, P5, P6, P7). Momentum holds in both halves, so flipping one half hurts: gains from −8.6 to +0.1 points.
- **P8 fails everywhere**, with gains near 0.

## The sweep: 44 of 7,300 tries pass (31 shared, then 1, 4, 4 and 4 in groups 1–4)
- **New and strongest: the daily reporters (39, top half).** 8 shared passes, all longer trends and trend counts. For the 24 allocations that report `SIGNED_VOLUME_1` every day (7% of rows), these are 3 to 4 times stronger:
  - 20-day trends: 10 at +19.6 against +4.9 on other days' rows; 9 at +17.4 against +3.8; also 32 and 16 at 20 days;
  - trend agreement (33) +14.5 against +5.9; also the streak (12), the last real move (35), and the biggest recent move (34);
  - **every third holds: +4.7 to +10.9 in the last third.**
  - Groups 3 and 4 show even bigger edges (+12 to +25), but fail the turnover-thirds test there. Every daily reporter, in every group, is in the group's fastest turnover third, so only one third counts.
- **Faster allocations, stronger trends (20, top half):** 7 shared passes and 2 in group 4. For example, 9 at 20 days is +7.1 against +3.7. This overlaps with the daily reporters, who are the fastest allocations.
- **Lively stretches, stronger moves (14, top half):** today's-move features where recent volatility is above its 20-day level.
  - Shared: 13z, 24, 28, 3a, 12 and 33.
  - Group 1: the group's move today, +12.7 against +6.3.
  - Group 2: the streak.
  - Group 3: 15, 24 and 13z, but their last third is near 0.
  - Group 4: 3a and 34.
- **High beta follows the group (17, top half):** 4z at 20 days +5.8 against +2.9, and 1 +5.2 against +2.9 (shared).
- **Trend-like allocations (22, top half):** today against the group (15), +8.9 against +7.1 (shared).
- **Flow (30 in 31's halves):** 4 shared and 2 in group 2. These mostly re-express today's move.
- **Skew (36):** reversal in calm stretches (shared), and with high volatility (group 2).
- **Adding 38 and 39 raised each group set's bar a little,** because there are more tries to beat. Four earlier passes dropped out: three in group 4 (15 with 22; 3a with 14 at 5 and 10 days) and 33 with 14 at 5 days, shared.

## Report day (38): 0 passes
- **Momentum is weaker on report days, but not beyond what random sets of days show.** Days differ a lot from each other, so random sets of days also swing the edges.
- The best try: group 1, the up-day count (11 at 10 days) on ordinary days, +10.3 against +5.2. It reached z 4.1, against a bar of 4.5.
- On report days themselves some edges flip (group 1's streak: −16.1), but those rows are few, so they don't clear the bar.

## Choices 1 and 2: what they change
- **They only matter for partner 31** (and 1% of turnover rows). Every other partner has a reading on every row.
- **With them:** 5 written pairs and 44 sweep tries pass. **Without them:** 5 and 43. **36 sweep passes are the same either way.**
- **Only with them (8):** the 6 flow tries (30 in 31's halves), and 2 turnover tries near the bar (9 at 20 days shared, 35 in group 4).
- **Only without them (7):** 5 tries with partner 31 whose gain comes mostly from 31's rows, not from 31's value.
  - Group 1's group signed volume (19) in 31's bottom half: gain +12.9 points without the choices, +2.6 with them. On the rows where 31 has a reading (report days and daily reporters), 19 is already −11.3 points alone.
  - Also 27 (group 4's move) in group 3, and 27 (group 2's move) in group 1.
  - Plus 2 near the bar in group 1 (7 with 14 at 10 days, 7 with 20).
- **Why they make sense now that 38 and 39 exist:**
  - 31 has a reading only on report days and for daily reporters: exactly the rows 38 and 39 pick out.
  - Without choice 1, 31's copies move those readings onto other rows, so the copies test "report-day rows against other rows". That's 38 and 39's job.
  - Without choice 2, 31 gets credit for its rows, counting 38 and 39's effect a second time.

## What it means
- **The pairs add information** on top of the features alone, mostly as "where momentum is stronger": daily reporters, fast allocations, lively stretches, high beta. No half of anything turns momentum into reversal, except P4 and P3 in group 3, and 36.
- **Step 2 asks the real question:** does any of it beat `sign(RET_1)` on the rows where it votes?

## Side finding: report days (exploratory; `sv1_presence.py`; now features 38 and 39)
- **One day a week, every row has `SIGNED_VOLUME_1`.**
  - 407 of 2,046 dev dates (19.9%); on other dates about 9% of rows have it.
  - 357 of the 406 gaps between report days are exactly 5 slots.
  - The test has 22 report days among its 120 dates.
- **On report days `sign(RET_1)` loses to always 1:**
  - all dev: 51.15% against 52.19% (−1.04 points);
  - thirds: +1.19, −2.38, −0.65;
  - groups 1–4: −3.39, −0.47, −0.63, −0.66.
- **On other days it wins:** 52.10% against 50.47% (+1.63) on the rows without `SIGNED_VOLUME_1`.
- **Why 38 and 39 are conditioners, not features:**
  - Neither points up or down by itself. On ordinary days "not a report day" would have to mean down, and those days go up 50.5% of the time.
  - What they say is which features work on that row.
  - The one direct use, "call up on report days", would be an up-only vote, which step 2's 60/40 and short-side gates rule out.
