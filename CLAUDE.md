# QRT Data Challenge: Asset Allocation Performance Forecasting

Challenge Data #167 (challengedata.ens.fr/challenges/167), run by Qube Research & Technologies. Predict the sign of each row's next-day return: 1 if `target > 0`, else 0. Scored on accuracy.

## Working with Kiran
- Explain in short bullet points: straight to the point, in simple words.

## Deadlines
- Two submissions per 24 hours. The platform counts the best public score unless another submission is selected, so select the final pick by hand (Submissions tab, "Select").
- Final pick chosen by the sealed run on Fri 11 Dec 2026; submitted and selected on the platform by Sat 12 Dec.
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
| `scoring.py` | Everything in "How results are scored", fold by fold. Reads dev rows only: embargo and sealed lines are never parsed. Choices this file leaves open are marked DEFAULT in its docstring |
| `baselines.py` | Step 1: scores always 1, `sign(RET_1)` both ways, and QRT's LightGBM (walk-forward, yardstick only), all groups and per group: `python baselines.py` (about 40 s). Writes `results/baselines_*.csv` |
| `test_scoring.py` | Checks `scoring.py` on made-up data with known answers: `python test_scoring.py` |
| `results/` | CSV results of the runs |

## The data
- A row is one allocation (a systematic strategy) on one date `TS`. There are 278 allocations in 4 `GROUP`s; an allocation never changes group.
- `RET_1` to `RET_20` are the allocation's last 20 daily returns, `RET_1` the most recent. `SIGNED_VOLUME_1` to `SIGNED_VOLUME_20` work the same way; `SIGNED_VOLUME_1` is about 74% missing. `MEDIAN_DAILY_TURNOVER` is one number per row.
- `TS` labels are shuffled. A row on day t+1 repeats `RET_1` to `RET_19` of the same allocation's row on day t as `RET_2` to `RET_20`. That is how `qrt_date_order.csv` rebuilt the order: one timeline of about 2,486 days. It is a reliable order but not an exact day count; it can slip by a day around dates where a group is missing. Groups 2 and 3 start alone; groups 4 and 1 join later.
- The 120 test dates sit outside that timeline, most likely after it: none lines up with any other date within 8 days, and 102 of them have all four groups.
- The day effect is mostly within groups. On dev, date-and-group means explain 14.9% of the target's variance, against 6.2% for date means. Knowing each date-and-group majority would score 61.6%, against 57.1% by date. Always predicting 1 scores 50.84% on dev, and 50.2% to 51.5% across the four folds.
- Day-to-day persistence of individual allocations fell over time. Lag-1 autocorrelation of an allocation's return minus its group's: 0.054 in early dev, 0.022 in the last 800 dev days, 0.023 in the test windows. Group averages stay between 0.054 and 0.064 throughout. The test looks like late dev.
- `RET_1` and the target are rough first readings. When the same day's return is reported again a day later, its sign matches 88–89% of the time, against 96% for older days (dev).

## Split (`qrt_date_order.csv`)
- Columns: `TS, time, run, pos_in_run, allocations, groups, block, fold`.
- `block`: `dev` (2,046 dates), `embargo` (20 dates), `sealed` (the last 456 dates).
- `fold` 0 to 3: four validation blocks of about 200 dates at the end of dev (`time` 1216 to 2015). Fold f trains on dev dates whose `time` is below the fold's first `time` minus 20. `fold` is -1 elsewhere.

## Rules
1. **The 20-day rule (Kiran, 7 Dec).** A feature may use only the row's own 20 days (returns and signed volumes), its `MEDIAN_DAILY_TURNOVER` and `GROUP`, and the other rows on the same `TS` (any group). Nothing from other dates, and no numbers estimated from the training data: no rulers, no per-allocation traits, no stored distributions. Fixed math is fine (dividing by a value's own volatility, the bell curve). Training is used only for decisions: which features and pairs pass, their direction and lookback, and the book. The time order is for validation, never a feature.
2. **The sealed block stays closed** until the pick rule is written down and the code is frozen with a hash: no targets, and no statistics on its returns or signed volumes (they are earlier sealed days' targets). Run it once.
3. **Decisions come from the four folds,** never from random-row or date-mixed cross-validation, and never from the public leaderboard.
4. **Write all code fresh, in this folder.** No code or data from any other project on this machine. The code and write-up may be published.
5. **Work is often driven remotely from a browser or phone.** Long runs write their results to `results/` as CSV and print a short summary.
6. **No machine learning** (decided 7 Dec). Features become calls through the book below: a fixed vote, with nothing fitted except each member's direction and lookback.

## Features (final, confirmed by Kiran 7 Dec)
- Lookbacks k: 3, 5, 10 and 20 days (presets need at least 5). "Today" is `RET_1`. Group and market values are averages over the rows on the same `TS`.
- No thresholds, and no rulers from training (decided 7 Dec): the test only has each row's own date, and a strategy can change after the training period. Each value becomes a number from 0 to 1 using only the rows on its own `TS`:
  - against its own other days in the 20-day window: the presets (4, 13), dispersion (5), and k-day volatility against the 20-day volatility (6, 14; k below 20);
  - against peers on the same `TS`: within the group (15, 16, 17, 20) or across all allocations (9);
  - shares as they are: breadth (3), up-day count ÷ k (11), signed streak ÷ 40 + 0.5 (12);
  - self-scaled numbers through a fixed bell curve (the normal CDF, so 0 becomes 0.5): z-scores against the window, and k-day means divided by their own standard deviation and multiplied by √k (1, 2, 7, 8, 10, 18, 19).
  - Nothing comes from history (rule 1). Beta (17) is computed from the same 20 days.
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

Dropped: raw `RET_1` (split into 1 and 15; `sign(RET_1)` stays as a baseline), distance from the k-day high, skew, kurtosis and the 20-day autocorrelation, raw `RET_2` to `RET_20`, raw signed volumes. Also dropped on 7 Dec: usual follow-through and hit rate, which came from training history. Their 20-day versions are the noisy 20-day autocorrelation (already dropped) and the up-day count at k = 20 (11).

## Pairs (written 7 Dec, before any result)
- A pair of two voting features joins only if its reasoned form beats the plain sum of its two parts (the free diversification gain) and the best fake partner over the same number of tries. A conditioner pair joins only if it beats the feature alone and the best fake condition over the same number of tries.
- A conditioner pair is an if-statement: the feature votes only on rows where the conditioner is in its top half (or, as a separate try, its bottom half), and stays silent elsewhere. The cut is fixed at the middle, never tuned.
- After the written pairs, sweep every voting feature with and without every conditioner (Kiran, 7 Dec). The written pairs are judged against fakes over their own five tries; the sweep against the best fake over all of its tries.
- Fakes: partners slide along `time` by at least 20 days; turnover (20), which barely changes, is swapped between allocations in the same group.
- P1. 15 × 17: an allocation that usually moves with its group but lagged it today catches up tomorrow.
- P2. 18 × 9: a move backed by flow in the same direction continues; a move against the flow reverts.
- P3. 20 × 9: momentum holds for slow, low-turnover allocations and fades for fast ones.
- P4. 2 × 6: group momentum holds in calm stretches and fades in wild ones.
- P5. 1 × 5: the group's move says more about each allocation when the group moved together.

## The book (no model; decided 7 Dec)
- Members: the features and pairs that passed, each with its direction (momentum or reversal) and lookback picked on the floor.
- A member's vote on a row is its percentile minus 0.5, flipped for reversal, so a 95th-percentile reading counts nine times a 55th. A pair votes like its direction feature, switched or flipped by its partner as its reason says.
- The call is 1 if the votes sum to 0 or more, else 0.
- Joining: start with the member with the best floor Sharpe. Add the next only if its daily P&L correlation with the book is under 0.4 and it raises the book's Sharpe on the folds.

## Training weights (decided 3 Dec)
- **Status (7 Dec): applies only if a model is ever trained. The current plan trains none.**
- **Why.** The target is a rough first reading. On dev, its sign matches the same day's return as reported two days later 61% of the time when |target| is under 0.02%, 88% around 0.06%, 94% around 0.11%, and 97–98% at every size above about 0.15%. At the same size, quiet and lively allocations differ by at most about 4 points, so size alone sets the weight.
- **Rule.** Train every model with `w = 1 - np.exp(-np.abs(y) / 0.0004)` (`y` is the target in decimals, so 0.0004 = 0.04%), rescaled to mean 1 within each training set and passed as `sample_weight`. The curve tracks the label's measured quality (2 × match rate − 1): 0.11% gets 0.94, 0.2% gets 0.99. It uses only the row's own target.
- **0.0004 is fixed.** Fitted on each fold's training rows alone, it came out at 0.043%, 0.041%, 0.038% and 0.038%. Use 0.0004 everywhere, including the final refit; never fit it on the sealed block.
- **Not raw |target|:** it keeps climbing after reliability flattens, and the biggest 10% of rows would carry 33% of the weight. **Not buckets:** they put cliffs at the edges.
- **Scoring stays unweighted.** Fold accuracy, daily P&L and the gates count every row once, as QRT does.
- **Check it.** Run each model weighted and unweighted on the same folds. Keep the weights only if the weighted version is at least as good on the worst fold.

## How results are scored
- Each row is a +1 or -1 bet. A date's P&L is 2 × (that date's accuracy − 0.5). Report the mean, Sharpe and t of the daily series per fold, against always 1 on the same dates.
- A single feature calls 1 above its middle (percentile 0.5) and 0 below, flipped for reversal. Also report its accuracy in its top 10%, middle 80% and bottom 10%.
- Gates: pick on the floor across neighbouring lookbacks, never the peak; one direction (momentum or reversal) in every fold; 0 calls right more than half the time, and 1 calls and 0 calls each beating their base rate; low correlation with always 1's daily P&L, which is this dataset's beta.
- Two nulls: shuffle the target within each (`TS`, `GROUP`) for cross-sectional features; slide whole dates along `time` (at least 20 days) for features that are the same across a (`TS`, `GROUP`) or a whole `TS`.
- Halves: folds 0–1 against folds 2–3. Both halves must be positive, and the weaker half must keep at least half the stronger half's Sharpe (default; Kiran can change it).
- Break it: remove the book's strongest member; the rest must still pass the gates.
- Report the deflated Sharpe ratio (for the number of tries) and the probability of backtest overfitting beside the results.

## Plan (revised 7 Dec; step 1 code built 7 Dec)
1. Mon 7 Dec: the scoring script (everything in "How results are scored", fold by fold) and the baselines: always 1, `sign(RET_1)`, and QRT's example model as a yardstick only, never a candidate. Submit `submission_all_ones.csv` once.
2. Tue 8 Dec: features 1–21, then the solo test of every voting feature × lookback × direction, shared and per group. Can run overnight.
3. Wed 9 Dec: pairs P1–P5, plus any others written down before their results; then the sweep of every voting feature with and without every conditioner. Can run overnight.
4. Thu 10 Dec: build the book; the halves and break-it checks; deflated Sharpe and PBO. Write the pick rule (at most four versions) and freeze the code with a hash.
5. Fri 11 Dec: run the sealed block once and pick.
6. Sat 12 Dec: call the test rows with the frozen book (nothing to refit: no numbers come from training), submit, and select the submission by hand.
7. Sun 13 to Tue 15 Dec: buffer, and the write-up (method only).

## Machine
Home PC: Ryzen 9 7900 (12 cores), 32 GB RAM. Laptop: Ryzen 7, 16 GB RAM. Both Windows. Python with pandas, numpy and scipy; lightgbm only for QRT's example baseline. Run the null tests in parallel with one worker per physical core (Task Manager → Performance → CPU → Cores). Long runs can go overnight, plugged in, with sleep turned off.
