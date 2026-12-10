# QRT Data Challenge: Asset Allocation Performance Forecasting

Challenge Data #167 (challengedata.ens.fr/challenges/167), run by Qube Research & Technologies. Predict the sign of each row's next-day return: 1 if `target > 0`, else 0. Scored on accuracy.

## Working with Kiran
- Explain in short bullet points: straight to the point, in simple words.
- No expected dates or deadlines in plans or messages (Kiran, 9 Dec): Kiran sets the timeline. Plans list steps in order.

## Submissions
- Two submissions per 24 hours. The platform counts the best public score unless another submission is selected, so select the final pick by hand (Submissions tab, "Select").
- Private leaderboard revealed 15 Dec 2026 at 23:59 GMT (about 08:00 on 16 Dec in Kuala Lumpur).

## Files in this folder
| File | What it is |
| --- | --- |
| `X_train_9xQjqvZ.csv` | 527,073 rows × 45 columns |
| `y_train_Ppwhaz8.csv` | `ROW_ID,target` (next-day return), same row order as X_train |
| `X_test_1zTtEnD.csv` | 31,870 rows, same columns as X_train |
| `sample_submission_SpGVFuH.csv` | `ROW_ID,prediction` with values 0 or 1. Submissions use this header |
| `submission_all_ones.csv` | Every row 1: the public board's base rate. Submit once as a yardstick; never select it. All 1s public score: 0.5033 (7 Dec) |
| `benchmark_submission.ipynb` | QRT's LightGBM benchmark. It reads `X_train.csv` etc. (edit the paths) and writes `ROW_ID,target` (the wrong header for a submission). It scores 52.22% in its own date-mixed cross-validation and 0.5079 on the public board |
| `qrt_date_order.csv` | Rebuilt time order of the training dates, and the split (below) |
| `qrt_order_split.py` | Rebuilds `qrt_date_order.csv` from X_train without reading targets: `python qrt_order_split.py . qrt_date_order.csv` |
| `scoring.py` | Everything in "How results are scored", fold by fold, or inside a picking window (`window`). Reads dev rows only: embargo and sealed lines are never parsed. Choices this file leaves open are marked DEFAULT in its docstring |
| `baselines.py` | Step 1: scores always 1, `sign(RET_1)` both ways, and QRT's LightGBM (walk-forward, yardstick only), all groups and per group: `python baselines.py` (about 40 s). Writes `results/baselines_*.csv` |
| `features.py` | Features 1–21 (`compute`, no targets), features 23–37 (`compute_new`, added 10 Dec, no targets; `compute_all` gives both), and feature 22, follow-through, measured on a picking window only (`follow_through`; block by block, fix 1: `follow_through_blocks`) |
| `solo.py`, `pairs.py`, `book.py` | Steps 2–4 (solo test; pairs and sweep; the book), each run inside one picking window. Libraries: `walkforward.py` runs them |
| `walkforward.py` | The walk-forward with the 8 Dec fixes: picks each fold on its 600-day window, scores the fold, applies the pick rule: `python walkforward.py` (about 10 min on 12 workers). Writes `results/walkforward_fix_*.csv` and `results/walkforward_fix_report.md`. The first run (before the fixes) is kept as `results/walkforward_*.csv` and `walkforward_report.md` |
| `walkforward_notes.py` | Four notes on the first walk-forward (before the fixes), written after it ran (follow-through in and out of sample, V2's Sharpe, the streak, the freeze when the pick is V1): `python walkforward_notes.py` (about 30 s). Writes `results/walkforward_notes.md` |
| `findings.py` | 8 Dec diagnostics on the 7 Dec in-sample results, kept for the record: `python findings.py` |
| `ret1_edge.py` | 9 Dec, exploratory, all dev days from day 0: the data's day counts, where `sign(RET_1)`'s edge comes from in each group (up and down calls, the group's move against the own move, thirds of dev), and whether the size of `RET_1` matters: `python ret1_edge.py` (seconds). Writes `results/ret1_edge_*.csv` and `results/ret1_edge_report.md`; the reading is in `results/ret1_edge_notes.md` |
| `ret1_moves.py` | 9 Dec, exploratory, all dev days: today's move as a forecast of tomorrow's direction by size in percent, the move relative to its group's average, how much of the move was the group's, and how closely each group moves together: `python ret1_moves.py` (seconds). Writes `results/ret1_moves_*.csv` and `results/ret1_moves_report.md`; the reading is in `results/ret1_edge_notes.md` |
| `ret2_moves.py` | 9 Dec, exploratory, all dev days: today's and yesterday's moves together. The 2-day move (own and against the group) against today's call, by group and third of dev; the 2-day move by size; today against yesterday (the step-back case); yesterday's effect at the same size of today's move; and today minus part of yesterday: `python ret2_moves.py` (seconds). Writes `results/ret2_moves_*.csv` and `results/ret2_moves_report.md`; the reading is in `results/ret1_edge_notes.md` |
| `ret1_tiers.py` | 9 Dec, exploratory, all dev days: inside each size tier of today's move (under 0.1%, 0.1–0.25%, 0.25–0.5%, 0.5% or more), 19 candidate features as calls in place of `sign(RET_1)`, and 11 splits looking for a half to flip, against a pass bar written in its docstring before the run (nothing passed): `python ret1_tiers.py` (about 15 s). Writes `results/ret1_tiers_*.csv` and `results/ret1_tiers_report.md`; the reading is in `results/ret1_edge_notes.md` |
| `ret1_switch.py` | 9 Dec, exploratory walk-forward on dev: switch between `sign(RET_1)` and always 1 per group, per tier, or per group and tier, re-picked every 21 slots on the 600 slots before, with one book or six overlapping books: `python ret1_switch.py` (seconds). Writes `results/ret1_switch_*.csv` and `results/ret1_switch_report.md`; the reading is in `results/ret1_edge_notes.md` |
| `screen.py` | Restart step 1 (10 Dec): the screen on all dev from day 0, singles. Every voting feature (1–21 and 23–37, each variant and lookback), shared and per group, against 100 random copies (30-slot blocks shuffled in time). It runs the thirds and groups (or turnover thirds) tests and the 4/13 presets rule: `python screen.py` (minutes). Writes `results/screen_singles.csv`, `results/screen_ideas.csv` and `results/screen_report.md`. The pairs and the sweep are in `screen_pairs.py` |
| `screen_pairs.py` | Restart step 1, pairs and the sweep (10 Dec), on all dev from day 0: the written pairs P1–P8 at each lookback, and the sweep (every voting feature at its best lookback × each conditioner column × top and bottom half). 100 random copies with the partner shuffled; 20, 22 and 39 are swapped between allocations instead. A pair must beat its feature alone, and the sweep's bar is standardized. Copies keep missing rows in place, and "alone" is measured on the partner's rows (all four: Kiran, 10 Dec). `python screen_pairs.py` (about 3.5 min on 12 workers) writes `results/screen_pairs_written.csv`, `results/screen_pairs_sweep.csv` and `results/screen_pairs_report.md`. `python screen_pairs.py --move-missing --alone-all-rows --tag literal` writes the same without the two choices as `results/screen_pairs_literal_*`. The reading is in `results/screen_pairs_notes.md` |
| `sv1_presence.py` | 10 Dec, exploratory, all dev days: report days (one date a week where every row has `SIGNED_VOLUME_1`), the allocations that report it daily, and the other rows. On each side: `sign(RET_1)` against always 1, by third and group, and a few features' tail edges: `python sv1_presence.py` (seconds). Writes `results/sv1_presence_*.csv` and `results/sv1_presence_report.md`; the reading is in `results/screen_pairs_notes.md` |
| `test_scoring.py`, `test_features.py`, `test_pairs.py`, `test_book.py`, `test_walkforward.py`, `test_screen.py`, `test_screen_pairs.py` | Checks on made-up data with known answers, e.g. `python test_walkforward.py` |
| `results/` | CSV results of the runs. The 7 Dec `solo_*`, `pairs_*` and `book_draft_*` files were picked on the folds themselves (in-sample), kept for the record |

## The data
- A row is one allocation (a systematic strategy) on one date `TS`. There are 278 allocations in 4 `GROUP`s; an allocation never changes group.
- `RET_1` to `RET_20` are the allocation's last 20 daily returns, `RET_1` the most recent. `SIGNED_VOLUME_1` to `SIGNED_VOLUME_20` work the same way; `SIGNED_VOLUME_1` is about 74% missing. It is there for every row on one date a week (report days: 407 of 2,046 dev dates, mostly 5 slots apart; 22 of the 120 test dates). On other dates only about 9% of rows have it, mostly 24 allocations that report it daily, all in their group's fastest turnover third (`sv1_presence.py`). `MEDIAN_DAILY_TURNOVER` is one number per row.
- `TS` labels are shuffled. A row on day t+1 repeats `RET_1` to `RET_19` of the same allocation's row on day t as `RET_2` to `RET_20`. That is how `qrt_date_order.csv` rebuilt the order: one timeline of about 2,486 days. It is a reliable order but not an exact day count; it can slip by a day around dates where a group is missing. Group 3 starts alone at `time` 0; groups 2, 4 and 1 join at `time` 493, 533 and 991 (dev rows, `ret1_edge.py`).
- The 120 test dates sit outside that timeline, most likely after it: none lines up with any other date within 8 days, and 102 of them have all four groups.
- The day effect is mostly within groups. On dev, date-and-group means explain 14.9% of the target's variance, against 6.2% for date means. Knowing each date-and-group majority would score 61.6%, against 57.1% by date. Always predicting 1 scores 50.84% on dev, and 50.2% to 51.5% across the four folds.
- Day-to-day persistence of individual allocations fell over time. Lag-1 autocorrelation of an allocation's return minus its group's: 0.054 in early dev, 0.022 in the last 800 dev days, 0.023 in the test windows. Group averages stay between 0.054 and 0.064 throughout. The test looks like late dev.
- `RET_1` and the target are rough first readings. When the same day's return is reported again a day later, its sign matches 88–89% of the time, against 96% for older days (dev).

## Split (`qrt_date_order.csv`)
- Columns: `TS, time, run, pos_in_run, allocations, groups, block, fold`.
- `block`: `dev` (2,046 dates), `embargo` (20 dates), `sealed` (the last 456 dates).
- `fold` 0 to 3: four validation blocks of about 200 dates at the end of dev (`time` 1216 to 2015). Fold f trains on dev dates whose `time` is below the fold's first `time` minus 20. `fold` is -1 elsewhere.
- The walk-forward (rule 3) picks each fold on the 600 days ending 20 days before it starts: fold 0 on `time` 596–1195, fold 1 on 796–1395, fold 2 on 996–1595, fold 3 on 1196–1795. The four folds hold 813 dates.
- The restart (below) uses no folds and no 20-day gap. The screen uses the thirds of dev, and the walk-forward makes a decision every 21 slots. The folds belong to the 8 Dec pipeline.

## Rules
1. **The 20-day rule (Kiran, 7 Dec).** A feature may use only the row's own 20 days (returns and signed volumes), its `MEDIAN_DAILY_TURNOVER` and `GROUP`, and the other rows on the same `TS` (any group). Nothing from other dates, and no numbers estimated from the training data: no rulers, no per-allocation traits, no stored distributions. Fixed math is fine (dividing by a value's own volatility, the bell curve). Training is used only for decisions: which features and pairs pass, their direction and lookback, and the book. The time order is for validation, never a feature. **One exception (Kiran, 8 Dec):** follow-through (22), a per-allocation trait. It is measured only on days before the decision it serves: the picking window, or in the screen the other two thirds of dev. It is never measured on the sealed block before that block is opened.
2. **The sealed block stays closed** until the pick rule is written down and the code is frozen with a hash: no targets, and no statistics on its returns or signed volumes (they are earlier sealed days' targets). Run it once.
3. **Walk-forward (restart, 10 Dec).** Decisions come only from days before the days they are scored on: a decision every 21 slots, on the 600 slots before it, with no gap. The screen reads all of dev, so the development walk-forward is in-sample for it, as in aggTrades; the sealed walk-forward is the test. Never pick on random-row or date-mixed cross-validation, or on the public leaderboard. (8 Dec version: each fold picked on the 600 days ending 20 days before it.)
4. **Write all code fresh, in this folder.** No code or data from any other project on this machine. The code and write-up may be published.
5. **Work is often driven remotely from a browser or phone.** Long runs write their results to `results/` as CSV and print a short summary.
6. **No machine learning** (decided 7 Dec). Features become calls through the book below: a fixed vote, with nothing fitted except each member's direction and lookback.

## Restart: the aggTrades pipeline from day 0 (Kiran, 10 Dec)
This is Kiran's aggTrades pipeline ("aggTrades Alpha Plan", 4 Nov 2026), mapped to QRT. It was written before any of its results.
- It replaces the 8 Dec pipeline: the folds and their 20-day gap, the window gates, the 7 Dec book, and the versions V1–V4 with their pick rule. Those sections stay below for the record.
- Rules 1, 2, 4, 5 and 6 still apply.

**Calendar**
- **Development:** the dev block (`time` 0–2015), from day 0. Look and change freely.
- **Development walk-forward:**
  - A decision every 21 slots from slot 600 (600, 621, …, 2007), each made on the 600 slots before it, with no gap (Kiran, 9 Dec).
  - Graded on slots 600–2015.
  - Like aggTrades' development walk-forward, it is in-sample for the screen, which reads all of dev.
- **Freeze:** the SHA-256 of the code and every setting go into CLAUDE.md. Nothing changes after.
- **Sealed walk-forward:**
  - The embargo and the sealed block (`time` 2016–2485) are opened together and run once.
  - Decisions keep coming every 21 slots, each made on the 600 slots before it.
  - Graded on slots 2036–2485.
- **Test:** the 120 test dates are called by the six books live at the last slot.

**The exam**
- Each row is a +1 or −1 bet on tomorrow's direction; a date's P&L is 2 × (accuracy − 0.5). There are no costs.
- The baseline is `sign(RET_1)`: wherever nothing votes, the call is `sign(RET_1)`.
- A strategy's **excess** is its daily P&L minus `sign(RET_1)`'s on the same dates.

**Series and random copies**
- A **series** is one of:
  - a voting feature at one variant and lookback (1–37; 21 means each runs shared and per group);
  - a written pair (P1–P8);
  - a sweep try.
- A conditioner (c) is never a series alone.
- **Random copies** (aggTrades' random series): a series' values are cut into 30-slot blocks and shuffled in time.
  - An allocation's own feature is shuffled per allocation, a group's per group, and a market one across all dates.
  - For a pair or a sweep try, the partner is shuffled instead. Partners that barely change in time are swapped between allocations in the same group instead, as in "Pairs": turnover (20), follow-through (22) and reports daily (39).

**Step 1 · Screen on all dev: is there any information?**
- Each series' values on all dev rows go into 10 equal-count buckets (per group: the group's rows). Equal values share a bucket. The outcome is the share of rows with `target > 0`.
- **Tail edge** = the top bucket's share minus the bottom bucket's. Positive means momentum (a high value calls up); negative means reversal.
- **A single passes** when:
  - its |tail edge| beats 95 of 100 random copies;
  - its tail edge has the same sign in each third of dev (`time` 0–671, 672–1343, 1344–2015; for a group, the thirds where it has rows);
  - shared: it has the same sign in at least 3 of the 4 groups. Per group: in at least 2 of the group's 3 turnover thirds (rows ranked by `MEDIAN_DAILY_TURNOVER` within the group that day), the stand-in for aggTrades' market-cap thirds.
  - A third, group or turnover third counts only where both tail buckets hold at least 100 rows.
- Features 4 and 13 pass only if all three presets pass, each at its own lookback, in the same direction (8 Dec; aggTrades' "3 normalizers in a band"). Only the z-score version goes on.
- **Then the pairs and the sweep.** This list is fixed now:
  - the written pairs P1–P8, at each lookback of their feature. A partner takes its feature's lookback, as in the 8 Dec code; 25 and 26 run at each of theirs.
  - the sweep: every voting feature at the lookback with its largest |tail edge| (4 and 13: the z-score preset), with each conditioner column, in its top half and in its bottom half. The report-day conditioners 38 and 39 joined on 10 Dec (Kiran), after the first run.
- **A pair passes** when all three:
  - its |tail edge| minus its feature's alone (its **gain**) is above 0: it beats its feature alone, as "Pairs" says (10 Dec).
  - its gain beats 95 of 100 copies with the partner shuffled. For the sweep, it must beat the best copy over all its tries in the group set (Kiran, 7 Dec), on the standardized scale (Kiran, 10 Dec): each try's gain is first put on the scale of its own copies, (gain − the copies' mean) ÷ their standard deviation.
  - its own tail edge passes the thirds and groups tests.
- Two more choices, kept by Kiran on 10 Dec after a run without them (`screen_pairs.py --move-missing --alone-all-rows --tag literal`). They change something only for a partner with missing readings: 31 (26% of rows have one) and 20 (99%).
  - A copy keeps the partner's missing rows in place.
  - "Its feature's alone" is measured on the rows where the partner has a reading.
- In the screen, 22 for each third's rows is measured on the other two thirds (as fix 1).
- Only passing series go to step 2.

**Step 2 · The grid, at each decision, on the 600 slots before it**
- **Cells** of each passing series: lookback (where it has one) × threshold t = 0, 0.05, …, 0.45 × direction (momentum, reversal).
- **Kiran's thresholds:** a cell votes only on rows where the series' value is more than t from 0.5.
  - Momentum calls up above 0.5 + t and down below 0.5 − t; reversal the opposite. `sign(RET_1)` calls the rest.
  - This replaces 7 Dec's "no thresholds" for votes; features stay as they are.
- **Score:** the Sharpe (√252) of the cell's excess daily P&L in the window.
- **Floor:** a cell's lowest score over its 3×3 neighbours (lookback × threshold, same direction; 1×3 for a series without lookbacks).
- **Gates** (A: one setting shared by every group; B: per group):

| Gate | A | B |
| --- | --- | --- |
| Floor | At or above the level only 5% of random copies reach (set once in development, then frozen) | At least 1.5 |
| Max drawdown of the excess P&L, scaled to 15% a year | Under 20% | Under 30% (under 40% if its Sharpe is 2.5 or more) |
| Votes | The median allocation gets a vote on at least 30 days a year | At least 50 dates with a vote |
| Short side | Up votes and down votes each beat their base rate | Down votes beat their base rate |
| 60/40 | Up votes are 40–60% of its votes | Up votes are 40–60% of its votes |
| Both | Daily P&L correlation with always 1 under 0.5; for 4 and 13, all three presets pass the same cell (3 in a band) | The same |

- A series' **net survivor count** = surviving cells in its dominant direction minus those in the other.
- B needs the group's own history: a group that started after the window's first slot gets no B settings in that window.

**Step 3 · The books**
- **A:** rank series by net survivor count. Hold the top K, each at its best survivor (highest floor) in its dominant direction, for every group.
- **B:** per group, rank series by the group's net survivor count. Hold the top K, each with the group's own settings.
- **K** = 3, 5 or uncapped, so there are six versions (A and B × K).
- **Votes:**
  - Each member votes +1 or −1 on its rows.
  - A new book every 21 slots is held 126 slots untouched, so six books are live, each with 1/6 of the vote.
  - The call is the sign of the summed votes. No vote, or a tie, gives `sign(RET_1)`.
- **Luck test:** the identical pipeline on 10 random copies (every series shuffled) gives 10 random books per version. A version must beat 9 of its 10 on excess P&L.

**Step 4 · The pick (fixed now)**
- Of the six versions, the pick is the one with the highest sealed-walk-forward Sharpe of excess P&L, among those that beat 9 of their 10 random books and keep their correlation with always 1 under 0.5. All six are reported.
- If none qualifies, the pipeline has found nothing better than `sign(RET_1)`, and Kiran decides what next.

## Features (1–22 confirmed by Kiran 7 Dec; 23–37 added 9 and 10 Dec; 38–39 added 10 Dec)
- Lookbacks k: 3, 5, 10 and 20 days (presets need at least 5). "Today" is `RET_1`. Group and market values are averages over the rows on the same `TS`.
- No rulers from training (decided 7 Dec), and no threshold inside a feature: the test only has each row's own date, and a strategy can change after the training period. Since 10 Dec, the restart's grid sets thresholds on a feature's 0–1 value: they decide where it votes, not what it is. Each value becomes a number from 0 to 1 using only the rows on its own `TS`:
  - against its own other days in the 20-day window: the presets (4, 13), dispersion (5), and k-day volatility against the 20-day volatility (6, 14; k below 20);
  - against peers on the same `TS`: within the group (15, 16, 17, 20, 22, 37) or across all allocations (9);
  - shares as they are: breadth (3), up-day count ÷ k (11), signed streak ÷ 40 + 0.5 (12), group follow-through (25), trend agreement (33), report day (38); a correlation as (x + 1) ÷ 2 (26); yes or no as 1 or 0 (39);
  - self-scaled numbers through a fixed bell curve (the normal CDF, so 0 becomes 0.5): z-scores against the window, and k-day means divided by their own standard deviation and multiplied by √k (1, 2, 7, 8, 10, 18, 19, 23, 24, 27–30, 32, 34–36). 31 is 30, flipped on a down day.
  - Nothing comes from history (rule 1), except follow-through (22). Beta (17) is computed from the same 20 days.
  - A conditioner's top half means above the middle of its own comparison.
- (c) marks a conditioner: it never votes alone, only inside a pair.

**The group's day**
1. Group today: mean `RET_1` over the group.
2. Group k-day return: group mean of each allocation's k-day mean.
3. Group breadth: share of the group with `RET_1 > 0`, and with a k-day mean above 0.
4. Group presets: the three presets of 13, on the group's daily mean.
5. Group dispersion (c): standard deviation of `RET_1` across the group.
6. Group volatility (c): standard deviation of the group's daily mean over k days.
7. Other groups today: mean `RET_1` of the other three groups.
8. Market k-day return: mean over every allocation on the `TS` of its k-day mean, for k = 1, 3, 5, 10 and 20.

**The allocation's own run**

9. k-day trend, raw: mean of `RET_1` to `RET_k`, ranked against every allocation on the same `TS`.
10. k-day trend, risk-adjusted: that mean divided by the standard deviation over the same k days, times √k (a t-stat), through the bell curve.
11. Up-day count: positive days among the last k.
12. Streak: consecutive up days (counted positive) or down days (negative) ending at `RET_1`. One rough `RET_1` sign resets it.
13. Own presets: percentile rank of `RET_1` among the last k days, today included (where today lands when the k days are lined up from lowest to highest); z-score of `RET_1` against those days' mean and standard deviation; and min-max position of the cumulative path over k days.
14. Volatility (c): standard deviation over k days.

**Against its group**

15. Today against the group: `RET_1` minus the group mean.
16. Rank in the group: percentile of the k-day trend within the group that day.
17. Beta to the group (c): the allocation's last 20 days against its group's daily mean over the same 20 days.

**Signed volume**

18. Signed-volume z-score: `SIGNED_VOLUME_2` against its own last k days in the window.
19. Group signed volume: group mean of `SIGNED_VOLUME_2`.

**What kind of allocation**

20. Turnover (c): log of `MEDIAN_DAILY_TURNOVER`, a column in the row.
21. `GROUP`: every feature is tested shared (one direction for all groups) and per group.

**Follow-through (added 8 Dec; rule 1's one exception)**

22. Follow-through (c): the correlation between `RET_1` and `target` over the allocation's rows in the picking window, pulled toward its group's value: (n × own + 600 × group) / (n + 600), where n is the allocation's rows in the window and group is the same correlation over all the group's rows in the window. Measured only on the picking window: never on the fold, and never on the sealed block before it is opened. Inside the window, each 200-day block's rows use 22 measured on the window's other two blocks; the fold uses 22 measured on the whole window (fix 1, 8 Dec). Top half within its group = trend-like; bottom half = reverting.

**Today's move, sized (added 9 Dec)**

23. Today, sized: `RET_1` ÷ the standard deviation of `RET_1` to `RET_20`, through the bell curve (not demeaned, like 1). It calls like `sign(RET_1)`, and a bigger move votes harder.
24. Today against the group, sized: the gap `RET_1` minus the group mean, ÷ the standard deviation of that gap over the 20 days (each day's return minus its group's mean that day), through the bell curve. A version of 15 whose middle is 0, not the group's median.

**Is momentum working now? (added 10 Dec)**

25. Group follow-through, own days (c): for each row, the share of day pairs in its last k days (k − 1 pairs, `RET_k` to `RET_1`) where a day's sign matched the next day's, averaged over its group on the same `TS`. A share as it is: above 0.5 means the group's moves have been carrying over.
26. Group follow-through, across strategies (c): for each day pair in the last k days, the rank correlation across the group's rows on the same `TS` between a day's move and the next day's. The average over the k − 1 pairs, as (x + 1) ÷ 2. Above 0.5 means the group's recent winners kept winning.

**Other groups and the fast half (added 10 Dec)**

27. One other group today: for a row in group g, feature 1's value for one other group h on the same `TS`. There are 12 pairs (g, h). Silent where group h is missing that day. Feature 7 pools the three other groups.
28. The fast half today: like 1, on the group's rows whose `MEDIAN_DAILY_TURNOVER` is above the group's median that day. Meant for the slow half (P8).

**The own move, other ways (added 10 Dec)**

29. Beta-adjusted today: the residual `RET_1` − beta × the group mean (beta as in 17, from the same 20 days), ÷ the residual's standard deviation over the 20 days, through the bell curve.
30. Today's flow: `SIGNED_VOLUME_1` against its own last k days (`SIGNED_VOLUME_1` to `SIGNED_VOLUME_k`), as a z-score through the bell curve. Silent where `SIGNED_VOLUME_1` is missing (about 74% of rows).
31. Flow behind today's move (c): 30 when `RET_1` is up, 1 minus 30 when it is down. Above 0.5 means today's flow went the way of today's move.
32. Volume-weighted trend: the sum of the last k returns, each weighted by its |signed volume| ÷ the mean |signed volume| of the 20 days (weight 1 where the signed volume is missing). Divided by (the 20-day standard deviation × √(sum of the squared weights)), through the bell curve.
33. Trend agreement: the share of the 1-, 3-, 5-, 10- and 20-day sums that are above 0. A share as it is.
34. Biggest recent move: the largest of the last k returns by size, with its sign, ÷ the 20-day standard deviation, through the bell curve.
35. Last real move: the most recent return at least as big as the median size of the 20 days, ÷ the 20-day standard deviation, through the bell curve.

**Shape of the 20 days (added 10 Dec)**

36. Skew: the sample skewness of `RET_1` to `RET_20` (adjusted for the number of days) ÷ its standard error for normal days, through the bell curve. The standard error is √(6n(n − 1) ÷ ((n − 2)(n + 1)(n + 3))), with n the days present (at least 10).
37. Kurtosis (c): the excess kurtosis of `RET_1` to `RET_20`, ranked within the group on the same `TS`.

**Report days (added 10 Dec, by Kiran, after the pairs screen; found on dev while checking its random copies)**

38. Report day (c): the share of the rows on the same `TS` that have `SIGNED_VOLUME_1`. On about one date a week every row has it (the top half). On the other dates about 9% of rows do.
39. Reports daily (c): on a date that is not a report day (38 at or below 0.5), 1 where the row has `SIGNED_VOLUME_1` and 0 where it does not. No reading on a report day, where every row has it. The top half is mostly 24 allocations that report it every day.
- Both are conditioners because neither points up or down by itself. They say which features work on that row: on dev, momentum is weak on report days and strong for the daily reporters.
- Unlike 1–37, they were found by looking at dev results, so the screen on dev is in-sample for them. The sealed walk-forward is their test.

Not added: distance from the k-day high. Measured on the k-day range, it is 1 minus 13's min-max preset, so 13 already tests it.

Dropped: raw `RET_1` (split into 1 and 15; `sign(RET_1)` stays as a baseline), distance from the k-day high, skew, kurtosis and the 20-day autocorrelation, raw `RET_2` to `RET_20`, raw signed volumes. Also dropped on 7 Dec: usual follow-through and hit rate, which came from training history. Their 20-day versions are the noisy 20-day autocorrelation (already dropped) and the up-day count at k = 20 (11). Follow-through came back on 8 Dec as 22, measured on the picking window only. On 10 Dec, skew and kurtosis came back as 36 and 37. The 20-day autocorrelation came back as 25, averaged over the group to cut the noise of one allocation's 20 days.

## Pairs (written 7 Dec, before any result; P5 rewritten 8 Dec; P6–P8 proposed 10 Dec, before any result)
- A pair of two voting features joins only if its reasoned form beats the plain sum of its two parts (the free diversification gain) and the best fake partner over the same number of tries. A conditioner pair joins only if it beats the feature alone and the best fake condition over the same number of tries.
- A conditioner pair is an if-statement: the feature votes only on rows where the conditioner is in its top half (or, as a separate try, its bottom half), and stays silent elsewhere. The cut is fixed at the middle, never tuned.
- After the written pairs, sweep every voting feature with and without every conditioner (Kiran, 7 Dec). The written pairs are judged against fakes over their own five tries; the sweep against the best fake over all of its tries.
- Fakes: partners slide along `time` by at least 20 days; turnover (20), which barely changes, and follow-through (22), which is fixed within a window, are swapped between allocations in the same group.
- P1. 15 × 17: an allocation that usually moves with its group but lagged it today catches up tomorrow.
- P2. 18 × 9: a move backed by flow in the same direction continues; a move against the flow reverts.
- P3. 20 × 9: momentum holds for slow, low-turnover allocations and fades for fast ones.
- P4. 2 × 6: group momentum holds in calm stretches and fades in wild ones.
- P5. 9 × 22 (8 Dec; it was 1 × 5): momentum for the top half of 22 (trend-like allocations), reversal for the bottom half (reverting ones).
- P6 (proposed 10 Dec). 23 × 25: momentum where the group's follow-through (25) is in its top half, reversal where it is in its bottom half (like P5). Today's move follows the group's recent habit.
- P7 (proposed 10 Dec). 24 × 26: the same for the move against the group, switched by follow-through across strategies (26).
- P8 (proposed 10 Dec). 28 × 20: the fast half's move today calls tomorrow for the slow half (20's bottom half); silent on the fast half. Fast strategies react first, and slow ones follow.

## The book (7 Dec; the 8 Dec pipeline's, replaced by the restart's books, kept for the record)
- Members: the features and pairs that passed, each with its direction (momentum or reversal) and lookback picked on the floor.
- A member's vote on a row is its percentile minus 0.5, flipped for reversal, so a 95th-percentile reading counts nine times a 55th. A pair votes like its direction feature, switched or flipped by its partner as its reason says.
- The call is 1 if the votes sum to 0 or more, else 0. Where every member is silent, the call is `sign(RET_1)` (fix 2, 8 Dec).
- Joining: start with the member with the best floor Sharpe. Add the next only if its daily P&L correlation with the book is under 0.4 and it raises the book's Sharpe in the picking window (rule 3).
- Features 4 and 13 join only as their z-score version, one vote per idea (the all-presets gate below).

## Training weights (decided 3 Dec)
- **Status (7 Dec): applies only if a model is ever trained. The current plan trains none.**
- **Why.** The target is a rough first reading. On dev, its sign matches the same day's return as reported two days later 61% of the time when |target| is under 0.02%, 88% around 0.06%, 94% around 0.11%, and 97–98% at every size above about 0.15%. At the same size, quiet and lively allocations differ by at most about 4 points, so size alone sets the weight.
- **Rule.** Train every model with `w = 1 - np.exp(-np.abs(y) / 0.0004)` (`y` is the target in decimals, so 0.0004 = 0.04%), rescaled to mean 1 within each training set and passed as `sample_weight`. The curve tracks the label's measured quality (2 × match rate − 1): 0.11% gets 0.94, 0.2% gets 0.99. It uses only the row's own target.
- **0.0004 is fixed.** Fitted on each fold's training rows alone, it came out at 0.043%, 0.041%, 0.038% and 0.038%. Use 0.0004 everywhere, including the final refit; never fit it on the sealed block.
- **Not raw |target|:** it keeps climbing after reliability flattens, and the biggest 10% of rows would carry 33% of the weight. **Not buckets:** they put cliffs at the edges.
- **Scoring stays unweighted.** Fold accuracy, daily P&L and the gates count every row once, as QRT does.
- **Check it.** Run each model weighted and unweighted on the same folds. Keep the weights only if the weighted version is at least as good on the worst fold.

## How results are scored
- The restart's tests are in its own section. This section is the 8 Dec pipeline's; both use its daily P&L, Sharpe, t, DSR and PBO.
- Each row is a +1 or -1 bet. A date's P&L is 2 × (that date's accuracy − 0.5). Report the mean, Sharpe and t of the daily series per fold, against always 1 on the same dates.
- A single feature calls 1 above its middle (percentile 0.5) and 0 below, flipped for reversal. Also report its accuracy in its top 10%, middle 80% and bottom 10%.
- Gates: pick on the floor across neighbouring lookbacks, never the peak; one direction (momentum or reversal) in every fold; 0 calls right more than half the time, and 1 calls and 0 calls each beating their base rate; low correlation with always 1's daily P&L, which is this dataset's beta.
- **All presets must pass (Kiran, 8 Dec).** Features 4 and 13 each count as one idea. An idea passes only if all three presets (percentile rank, z-score, min-max) pass every gate at their own picks, in the same direction. Only the z-score version may then join the book, so each idea gets one vote.
- **60/40 (Kiran, 8 Dec).** A feature or pair passes only if its 1 calls are between 40% and 60% of the rows it votes on, inside the picking window (Kiran's long/short balance rule).
- Two nulls: shuffle the target within each (`TS`, `GROUP`) for cross-sectional features; slide whole dates along `time` (at least 20 days) for features that are the same across a (`TS`, `GROUP`) or a whole `TS`.
- Halves: folds 0–1 against folds 2–3. Both halves must be positive, and the weaker half must keep at least half the stronger half's Sharpe (default; Kiran can change it).
- Break it: remove the book's strongest member; the rest must still pass the gates.
- Report the deflated Sharpe ratio (for the number of tries) and the probability of backtest overfitting beside the results.

## Gates inside a picking window (Kiran, 8 Dec; replaced by the restart, kept for the record)
- "One direction in every fold" becomes "one direction in each of the window's three 200-day blocks".
- Halves become the window's first 300 days against its last 300 (both positive, the weaker keeps at least half the stronger's Sharpe).
- Nulls, fakes, floors, correlations, Sharpe, book joining, DSR and PBO are all computed inside the window only.
- A per-group member needs its group present in all three blocks; otherwise that group gets shared members only.
- The whole book must pass these gates too, or that window uses V1 (fix 3, 8 Dec).

## Versions and the pick rule (written 8 Dec, before the walk-forward ran; replaced by the restart, kept for the record)
- V1: `sign(RET_1)` on every row. No picking.
- V2: the book from shared members only (one rule for all groups).
- V3: the full book: shared and per-group members, the written pairs and the sweep.
- V4: V3 without the sweep pairs.
- Pick rule: score every version on the 813 fold days, each fold picked from its own window. Among V2–V4, keep those whose mean daily P&L beats V1's in at least 3 of the 4 folds. If none are left, the pick is V1. Otherwise the pick is the one with the highest pooled t against V1 (its daily P&L minus V1's). On a tie, the one with fewer members.

## Walk-forward fixes (Kiran, 8 Dec, after the first walk-forward; written before the rerun; replaced by the restart, kept for the record)
The first walk-forward picked V1. Two flaws in the picking held the books back. These fixes are made once, before one rerun; V1–V4 and the pick rule stay as written above.
1. **Follow-through (22) inside a window.** For each of the window's three 200-day blocks, 22 is measured on the window's other two blocks, so a pair using 22 is never judged on the targets that measured it. The fold still uses 22 measured on the whole window.
2. **Rows with no vote.** Where every book member is silent, the call is `sign(RET_1)`, not 1. The book's in-window P&L, correlations and joining use this too, so a book with no members is exactly V1.
3. **Book gates.** The whole book must pass the same gates as a member inside its window, including 60/40 and low beta (correlation with always 1 under 0.4). If it fails, that window uses V1.
4. **Report.** As before, plus each version's share of 1 calls and its correlation with always 1 on the folds.

## Plan (restart, 10 Dec; steps in order)
1. (done) The rules: the restart section, features 23–37 and pairs P6–P8 in this file.
2. (done) Features 23–37 in `features.py` (`compute_new`), with checks.
3. (done) Step 1, singles: screen every voting feature on all dev, shared and per group (`screen.py`). 130 of 400 tries go on (32 shared, all momentum). Reading: `results/screen_notes.md`.
4. (done) Step 1, pairs and the sweep (`screen_pairs.py`), with 38 and 39 and the standardized bar (Kiran, 10 Dec).
   - 5 of 130 written tries pass, none in its reasoned direction.
   - 44 of 7,300 sweep tries pass: 8 with 39, none with 38.
   - Without choices 1 and 2: 5 and 43, with 36 sweep passes in common. Kiran kept both choices.
   - Reading: `results/screen_pairs_notes.md`.
5. Steps 2 and 3: the grid, the books and the development walk-forward. The six versions are scored against `sign(RET_1)` and against their random books.
6. Freeze.
7. The sealed walk-forward, run once; step 4 picks a version.
8. Call the test rows with the last six books, and write the submission file (`ROW_ID,prediction`, 31,870 rows, same order as X_test). Kiran submits and selects it by hand.
9. The write-up (method only).

The 8 Dec plan (folds, V1–V4) got as far as its rerun (branch `walk-forward-fix`), and both of its runs picked V1. Its steps were:
1. The scoring script and the baselines.
2. The 7 Dec in-sample run.
3. The walk-forward, and its rerun with the fixes.

## Machine
Home PC: Ryzen 9 7900 (12 cores), 32 GB RAM. Laptop: Ryzen 7, 16 GB RAM. Both Windows. Python with pandas, numpy and scipy; lightgbm only for QRT's example baseline. Run the null tests in parallel with one worker per physical core (Task Manager → Performance → CPU → Cores). Long runs can go overnight, plugged in, with sleep turned off.
