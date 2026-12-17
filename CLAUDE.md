# QRT Data Challenge: Asset Allocation Performance Forecasting

Challenge Data #167 (challengedata.ens.fr/challenges/167), run by Qube Research & Technologies. Predict the sign of each row's next-day return: 1 if `target > 0`, else 0. Scored on accuracy.

## Working with Kiran
- Explain in short bullet points: straight to the point, in simple words.
- No expected dates or deadlines in plans or messages (Kiran, 9 Dec): Kiran sets the timeline. Plans list steps in order.

## Submissions
- Two submissions per 24 hours. The platform counts the best public score unless another submission is selected, so select the final pick by hand (Submissions tab, "Select").
- The test is split into a public part and a private part, and the private part decides the final ranking (site FAQ). The public part is exactly half the rows, 15,935. This was inferred on 13 Dec from three public scores: 15,935 and 31,870 are the only row counts that make each one a whole number of right rows. A split that exact is most likely by rows, so the private half has the same 120 dates.
- Private leaderboard revealed 15 Dec 2026 at 23:59 GMT (about 08:00 on 16 Dec in Kuala Lumpur).

## Files in this folder
| File | What it is |
| --- | --- |
| `X_train_9xQjqvZ.csv` | 527,073 rows × 45 columns |
| `y_train_Ppwhaz8.csv` | `ROW_ID,target` (next-day return), same row order as X_train |
| `X_test_1zTtEnD.csv` | 31,870 rows, same columns as X_train |
| `sample_submission_SpGVFuH.csv` | `ROW_ID,prediction` with values 0 or 1. Submissions use this header |
| `submission_sealed.csv` | The submission (plan item 13, 13 Dec): ridge_600's calls on the 31,870 test rows, from the sealed run. Public score 0.5062 (13 Dec). Selected by hand (13 Dec) |
| `submission_all_ones.csv` | Every row 1: the public board's base rate. Submit once as a yardstick; never select it. All 1s public score: 0.5033 (7 Dec) |
| `submission_sign_ret1.csv` | `sign(RET_1)`'s calls on the 31,870 test rows (`models.direction`: a flat or missing `RET_1` counts as up; the test has none). Submit once as a yardstick; never select it. Public score 0.5064 (13 Dec) |
| `README.md` | The write-up (plan item 14), in Kiran's voice: the method, the dev, sealed, public and private results, and the credits, which say Kiran designed the pipeline and Claude Code helped write the code |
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
| `grid.py` | Restart step 2 (v2, 12 Dec): the grid at each of the 68 decisions on dev (slots 600–2007, each on the 600 slots before it), for the series that passed step 1 and for 10 coin-flip copies of each, at both floors (1.5 and 1.2): `python grid.py`. Writes `results/grid_series.csv` (real), `results/grid_copies.csv` and `results/grid_report.md` |
| `agreement.py` | Restart step 3, first part (12 Dec): the agreement table that sets X, on dev, without targets. At each decision, unit and floor, the series with a setting, their calls, each pair's agreement, the members an uncapped book gets at X = 50–100%, each series' share of `sign(RET_1)`'s call, and where an equal vote of the members calls against `sign(RET_1)`: `python agreement.py` (about 2 min, after `grid.py`). Writes `results/agreement_pairs.csv`, `results/agreement_joins.csv`, `results/agreement_series.csv` and `results/agreement_report.md` |
| `books.py` | Restart step 3 (12 Dec): the books on the development walk-forward, with X = 90%. At each decision, for the real series and the 10 coin-flip copies: ranking, joining, members and stops; then the six versions × twenty-four combinations walked over slots 600–2015, the four ways to judge luck, and each way's false-pass rate on placebos: `python books.py` (after `grid.py`). Writes `results/books_walks.csv`, `results/books_luck.csv`, `results/books_daily.csv`, `results/books_members.csv` and `results/books_report.md` |
| `sv1_presence.py` | 10 Dec, exploratory, all dev days: report days (one date a week where every row has `SIGNED_VOLUME_1`), the allocations that report it daily, and the other rows. On each side: `sign(RET_1)` against always 1, by third and group, and a few features' tail edges: `python sv1_presence.py` (seconds). Writes `results/sv1_presence_*.csv` and `results/sv1_presence_report.md`; the reading is in `results/screen_pairs_notes.md` |
| `models.py` | The models (12 Dec; CLAUDE.md, "The models"): S, T and F, the four models (pooled ridge, hierarchical, LightGBM, XGBoost) on two windows (8 tries, each at three settings), refitted at the 68 dev decisions; the dev exam (floor, placebo over all logged tries, t) and the decay check: `python models.py` (about 36 min on 4 workers). Writes `results/models_tries.csv` (the try log), `results/models_exam.csv`, `results/models_daily.csv`, `results/models_decay.csv`, `results/models_fits.csv` and `results/models_report.md`. Its inputs and the calls go to `cache/models/` (not committed). `python models.py --extra` (13 Dec, about 1 min) runs the six extra tries ("Extra tries" in "The models") and judges every logged try against the bar over all of them: `results/models_extra_exam.csv`, `results/models_extra_verdict.csv`, `results/models_extra_decay.csv`, `results/models_extra_fits.csv` and `results/models_extra_report.md`. The tries join the try log and `results/models_daily.csv`; the 12 Dec exam and report stay as they were. Choices this file leaves open are marked DEFAULT in its docstring |
| `sealed.py` | The sealed walk-forward, step 4's pick and the submission (12 Dec; plan items 12 and 13): the locked-in pick, ridge_600 (13 Dec), and, report only, the other tries that passed a dev exam (ridge_all, hier_600, hier_all, ens_600), refitted at the 22 sealed decisions, the yardsticks (Ball at 1.2's books from decision 1923, the fallback switch), the grading on slots 2036–2485 beside each line's dev numbers, the pick, the last fit after slot 2485 and the test calls. `python sealed.py --hashes` prints the SHA-256 of every file the run reads, for the freeze. `python sealed.py --dry-run` rehearses the whole run on a stand-in (dev slots 1546–2015 copied to 2016–2485; the sealed block is never read) and writes to `cache/sealed_dry/` (about 1.5 min). `python sealed.py --open-sealed` is the sealed run, once: it stops unless every frozen file matches the freeze table in CLAUDE.md and `results/sealed_report.md` does not exist. It writes `results/sealed_*.csv`, `results/sealed_report.md` and `submission_sealed.csv`. Choices this file leaves open are marked DEFAULT in its docstring |
| `test_scoring.py`, `test_features.py`, `test_pairs.py`, `test_book.py`, `test_walkforward.py`, `test_screen.py`, `test_screen_pairs.py`, `test_grid.py`, `test_agreement.py`, `test_books.py`, `test_models.py`, `test_sealed.py` | Checks on made-up data with known answers, e.g. `python test_walkforward.py` |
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
1. **The 20-day rule (Kiran, 7 Dec).** A feature may use only the row's own 20 days (returns and signed volumes), its `MEDIAN_DAILY_TURNOVER` and `GROUP`, and the other rows on the same `TS` (any group). Nothing from other dates, and no numbers estimated from the training data: no rulers, no per-allocation traits, no stored distributions. Fixed math is fine (dividing by a value's own volatility, the bell curve). Training is used only for decisions: which features and pairs pass, their direction and lookback, the book, and the models' fitted numbers (Kiran, 12 Dec). The time order is for validation, never a feature. **Exceptions (Kiran, 8 and 12 Dec):** per-allocation traits learned from targets: follow-through (22), drift, and the hierarchical model's own numbers for each allocation ("The models"). Each is measured only on days before the decision it serves: the picking window, a model's training window, or, in the screen, the other two thirds of dev. None is measured on the sealed block before that block is opened. A row's `ALLOCATION` is used only to look them up.
2. **The sealed block stays closed** until the pick rule is written down and the code is frozen with a hash: no targets, and no statistics on its returns or signed volumes (they are earlier sealed days' targets). Run it once.
3. **Walk-forward (restart, 10 Dec).** Decisions come only from days before the days they are scored on: a decision every 21 slots, on the 600 slots before it, with no gap. The models also run on all slots before the decision (Kiran, 12 Dec). The screen reads all of dev, so the development walk-forward is in-sample for it, as in aggTrades; the sealed walk-forward is the test. Never pick on random-row or date-mixed cross-validation, or on the public leaderboard. (8 Dec version: each fold picked on the 600 days ending 20 days before it.)
4. **Write all code fresh, in this folder.** No code or data from any other project on this machine. Methods and settings may come from lucaspaulien/qrt-allocation-returns and MarcoGaloppo/qrt-hierarchical-bayes (both MIT), and the write-up credits them (Kiran, 12 Dec). The code and write-up may be published.
5. **Work is often driven remotely from a browser or phone.** Long runs write their results to `results/` as CSV and print a short summary.
6. **Machine learning, beside the books (Kiran, 12 Dec; replaces 7 Dec's "no machine learning").** Four models may make the calls, as written in "The models". Their inputs and settings are fixed before any run, and every model run on dev is logged as a try. The books keep their rule: a fixed vote, with nothing fitted except each member's direction, lookback and threshold, and, in the weighted and ranked votes, its floor Sharpe from the window. With the fallback switch on, each group's fallback call (one of three) also comes from the window.

## Restart: the aggTrades pipeline from day 0 (Kiran, 10 Dec)
This is Kiran's aggTrades pipeline ("aggTrades Alpha Plan", 4 Nov 2026), mapped to QRT. It was written before any of its results. Steps 2–4 are v2 (12 Dec): revised after Kiran's rule-by-rule review, before any v2 result (the "v2" list below says what changed).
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
  - Decisions keep coming every 21 slots, each made on the 600 slots before it (a model: on its window; see "The models").
  - Graded on slots 2036–2485.
- **Test:** the 120 test dates are called by step 4's pick, fitted once more after the last slot (see "The models"), or by `sign(RET_1)` if nothing was picked.

**The exam**
- Each row is a +1 or −1 bet on tomorrow's direction; a date's P&L is 2 × (accuracy − 0.5). There are no costs.
- The baseline is `sign(RET_1)`: wherever nothing votes, the call is `sign(RET_1)`, unless step 3's fallback switch is on.
- A cell's **own P&L** on a date (v2): over its unit's rows (A: every group; B: one group), the sum of its votes × (+1 if the row went up, −1 if not), silent rows 0, divided by the unit's rows that date.
- A book's **excess** is its daily P&L minus `sign(RET_1)`'s on the same dates. Only finished books are judged on it: the luck test and step 4 (v2).

**v2 (Kiran, 12 Dec, written before any v2 result)**
The 10 Dec mapping, checked rule by rule against QRT (the "QRT pipeline v2" page). What changed:
- **Score.** Each cell is scored on its own P&L, not its excess over `sign(RET_1)`. The excess score was the one QRT addition to the Alpha Plan; aggTrades scored each strategy on its own P&L. It asked every series to beat today's move alone, so `sign(RET_1)` and feature 23 scored exactly 0, and the pipeline could never find the strongest signal in the data.
- **Floor.** Fixed and the same in every unit, with two run side by side: 1.5 (Kiran's crypto bar, aggTrades' B) and 1.2 (Kiran: a cell here can vote every day). The Alpha Plan's A floor, the level only 5% of random copies reach, is printed beside them, not used.
- **Removed:** A's vote gate (the plan's "median coin ≥ 30 trades a year"; it shut out 39, which votes for 24 allocations by design), B's 50 dates, the short-side gate and the 60/40 rule. Accuracy counts up and down calls alike, and the correlation gate stops a cell that rides the up-drift.
- **New:** a cell needs at least 10 dates with a vote in the window, so a few lucky votes can't pass (it takes 9 of 10 right at 1.5 and 8 of 10 at 1.2).
- **Drawdown:** under 30% (40% if Sharpe ≥ 2.5) in every unit; A's 20% goes.
- **Ranking:** the net survivor share, not the count. aggTrades' series all had the same 4,500 settings; here a series has 10 to 50 cells per direction.
- **Books:** joining by call agreement, three voting systems, stops (from Kiran's "Ratio and Exit Test", 12 Nov, where they were a report only), and a fallback switch for rows where no member votes (Kiran, 12 Dec, after step 2: in group 3, `sign(RET_1)`'s Sharpe falls from 4.9 to −0.6 across the thirds of dev). Twenty-four combinations run on dev, and Kiran chooses one before the freeze.
- **Luck (Kiran, 12 Dec, after the first step 2 run).** The first random copies, shuffled in time within each allocation, kept each allocation's long-run drift, dev's future included: 44% of A's copy series got a setting at 1.5. The copies now flip a series' direction at random instead (coin flips: 4.6% in A). Four ways to judge luck run side by side, and Kiran chooses one before the freeze: none, the luck test on the coin-flip copies, a t-stat, and a placebo test.

**Series and random copies**
- A **series** is one of:
  - a voting feature at one variant and lookback (1–37; 21 means each runs shared and per group);
  - a written pair (P1–P8);
  - a sweep try.
- A conditioner (c) is never a series alone.
- **Random copies** (aggTrades' random series): a series' values are cut into 30-slot blocks and shuffled in time.
  - An allocation's own feature is shuffled per allocation, a group's per group, and a market one across all dates.
  - For a pair or a sweep try, the partner is shuffled instead. Partners that barely change in time are swapped between allocations in the same group instead, as in "Pairs": turnover (20), follow-through (22) and reports daily (39).
  - These are step 1's copies. The luck test's copies (step 2) are coin flips instead (12 Dec). Step 1's passes stand: there, the drift its shuffled copies kept only made the bar harder.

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

**Step 2 · The grid, at each decision, on the 600 slots before it (v2)**
- **Grid series.** One idea with only its lookback varying, in each unit where it passed step 1 (shared: A; group g: B in g):
  - a single: a feature variant (features.py's `family`, such as f09, f13z, f03b or f27_h2) at all its lookbacks;
  - a written pair: the pair at all its lookbacks, the partner following the feature's lookback as in step 1;
  - a sweep try: its feature at the screened lookback, in the conditioner's half, at all the conditioner's lookbacks (6 and 14: 3, 5, 10; 25, 26 and 31: 3, 5, 10, 20; the others have none).
  - It enters a unit when at least one of its lookbacks passed step 1 there. All its lookbacks are then cells, so the floor can test the neighbours.
- **Cells:** lookback × threshold t = 0, 0.05, …, 0.45 × direction (momentum, reversal).
- **Kiran's thresholds:** a cell votes only on rows where the series' value is more than t from 0.5.
  - Momentum calls up above 0.5 + t and down below 0.5 − t; reversal the opposite. It is silent elsewhere.
  - This replaces 7 Dec's "no thresholds" for votes; features stay as they are.
- **Score:** the Sharpe (√252) of the cell's own daily P&L over its unit's dates in the window. A cell with fewer than 10 dates with a vote has no score.
- **Floor:** a cell's lowest score over its 3×3 neighbours (lookback × threshold, same direction; 1×3 for a series without lookbacks). A neighbour with no score fails the floor.
- **Gates**, the same in every unit (a cell that passes them all survives):
  - the floor at least 1.5, and separately at least 1.2: two runs side by side;
  - at least 10 dates with a vote;
  - max drawdown of the own P&L, scaled to 15% a year, under 30% (under 40% if the cell's Sharpe is 2.5 or more). The P&L adds up from 0 at the window's start, and the drawdown is the deepest fall below its running high, with the start counting as a high;
  - daily P&L correlation with always 1 (same unit and dates) under 0.5;
  - 4 and 13: the pct and mm presets survive the same cell (3 in a band). Only the z-score preset votes.
- A series' **net survivor share** = (its survivors in its dominant direction − those in the other) ÷ its cells per direction. A series with as many survivors each way has no dominant direction and a share of 0.
- Its **setting**: its survivor in the dominant direction with the highest floor (ties: the higher Sharpe, then the lower t, then the shorter lookback).
- B needs the group's own history: a group that started after the window's first slot gets no B settings in that window.
- Feature 22 (one sweep try uses it) is measured on the window only. In the window, each 200-slot block uses 22 measured on the other two (fix 1); a book's hold uses 22 measured on the whole window.
- **Random copies** for the luck test, 10 per run: coin flips (Kiran, 12 Dec). A copy keeps the series' values but flips its direction at random per 30-slot block, at its feature's level (per allocation, per group, or per block of dates): x becomes 0.5 + s × (x − 0.5), with s = +1 or −1. A pair's or sweep try's partner is kept. All lookbacks of a series share copy c's flips. The copies then go through the same grid and gates.
- **Report:** each unit's copy level (the best floor only 5% of copy series reach in a window: the Alpha Plan's A floor), and the share of copy series with a setting at each floor, beside the real series'.

**Step 3 · The books (v2)**
- **A:** rank A's series by net survivor share. **B:** per group, rank the group's series by their share. A series with a share of 0 is never held.
- **Joining:** in rank order, a series is skipped if its calls (at its setting) agree with a member's on more than X% of the rows both vote on in the window. Agreement uses no targets; X is set from a dev agreement table before any book is scored. **X = 90%** (Kiran, 12 Dec, from `results/agreement_report.md`: copies, such as one feature with another partner, or the series that read today's move, agree 93–100%; different ideas mostly 50–90%).
- **K** = 3, 5 or uncapped: the first K series that join. Six versions (A and B × K). Each member keeps its setting for the book's 126 slots.
- **Voting: three systems, side by side.**
  - Equal: each member votes +1 or −1.
  - Weighted: each member's vote counts its floor Sharpe from the window.
  - Ranked: on each row, the voting member with the highest floor decides; the next one speaks only where all higher ones are silent.
- **Live books:** a new book every 21 slots is held 126 slots, so six are live, each with an equal say. A book's vote on a row lies between −1 and +1: equal and weighted, its members' votes summed and divided by their total weight at its decision (equal: the member count); ranked, the deciding member's vote. The call is the sign of the six books' votes summed. No vote, or a tie, gives `sign(RET_1)`.
- **Stops** (Kiran's "Ratio and Exit Test", 12 Nov):
  - Each member's own P&L at its full vote is tracked from its book's first slot, using only dates already scored.
  - 1 swing = its daily P&L standard deviation in the window × √126: its expected move over a hold.
  - When it falls 1.5 swings below its running high (the start counts as a high, at 0), its weight halves from the next date. At 2.5 swings it is out for the rest of the book. No re-entry.
  - The book keeps the scale set at its decision. In the ranked system, a halved member also sorts by its halved floor.
- **Fallback switch** (Kiran, 12 Dec), on or off. Off: a row where no book votes, or where the books tie, gets `sign(RET_1)`. On: it gets its group's fallback. At each decision, for each group, that is whichever of `sign(RET_1)`, always 1 and minus `sign(RET_1)` has the highest own Sharpe on the group's rows in the window (ties: in that order). It is used until the next decision, in A and B alike. A group without a full window keeps `sign(RET_1)`.
- **Twenty-four combinations:** floor (1.5, 1.2) × voting (equal, weighted, ranked) × stops (on, off) × fallback (on, off), each for the six versions, on the development walk-forward. Before the freeze, Kiran chooses one combination from these results; the sealed run runs only its six versions.
- **Luck: four ways, side by side** (Kiran, 12 Dec), each reported for every version and combination. Kiran chooses one before the freeze, with the combination:
  - none: only step 4's excess Sharpe above 0;
  - the luck test: the identical pipeline (grid, gates, ranking, joining, voting, stops, fallback) on the 10 coin-flip copies gives 10 random books per version and combination. A version must beat 9 of its 10 on the Sharpe of excess P&L;
  - the t-stat: the t-stat of the version's daily excess P&L is at least 2;
  - the placebo: the version's excess Sharpe beats 95 of 100 placebos. A placebo is its own daily excess P&L with the sign flipped at random per 30-slot block, so no edge is left.
- **Which way is better:** each way is also run on 100 placebos per version and combination, which counts how often it passes a book with no edge. That rate is reported beside the real versions it passes.
- **After step 3 (Kiran, 12 Dec):** no combination clearly beat `sign(RET_1)`, so the books become yardsticks. Ball at 1.2 (weighted, stops off, fallback on) and the fallback switch alone run in the sealed walk-forward and are reported, but are never picked. The models are the candidates. This replaces step 3's two choices before the freeze (one combination and one way to judge luck).

**The models (Kiran, 12 Dec; written before any model run)**

*The question*
- **What each model answers:** for each row, will tomorrow go the way of today's move?
- **Today's direction s:** +1 when `RET_1` is above 0, −1 when it is below 0. A flat or missing `RET_1` counts as up, as in the books.
- **The label:** 1 where `sign(RET_1)`'s call was right, else 0.
- **The call:** `sign(RET_1)` where the model's probability of "yes" is 0.5 or more, and the opposite where it is below 0.5.
- **Why this works:** a model that learns only the average gives `sign(RET_1)`, so every gain or loss comes from the rows it flips.
- **Turning:** a voting feature x becomes "agrees with today's move": 0.5 + s × (x − 0.5), the coin-flip copies' formula. Conditioners stay as they are.

*Inputs*
- **S, 4 columns:**
  - the size of today's move: 23 turned, which equals 0.5 + |23 − 0.5|;
  - days 2–5: the mean of `RET_2` to `RET_5`, divided by the standard deviation of `RET_1` to `RET_20`, times √4, through the bell curve, then turned (MarcoGaloppo's second input);
  - the group's move today: feature 1, turned;
  - s itself.
- **T, 2 columns, traits from the training window:**
  - follow-through: 22's pulled correlation itself, not its rank within the group, so the model sees the level. Not turned.
  - drift: the share of the allocation's window rows with `target > 0`, pulled toward its group's share the same way as 22, (n × own + 600 × group) ÷ (n + 600), then turned.
  - Fix 1 applies: the window is cut into three equal blocks, and each block's rows use T measured on the other two. Calls after the decision use T measured on the whole window.
- **F, 42 columns: every other feature, once each:**
  - at 10 days where it has a lookback; 4 and 13 as z-scores; 3 as 3a and 3b; 27 as three columns, one per other group, in group order;
  - voting features turned, conditioners as they are;
  - `GROUP` as four yes/no columns;
  - 1 and 23 are left out because they're already in S, and 22 because it's in T.
- **Missing readings:** the trees leave them missing; the linear models use 0.5 (no lean).

*Windows (each one is a separate try)*
- **600:** the 600 slots before the decision.
- **All:** every slot before the decision, from slot 0.
- **Late groups:** a group gets model calls only once it has 600 slots of history before the decision. Until then its rows get `sign(RET_1)`, as in the fallback switch. On dev, that's group 2 from decision 1104, group 4 from 1146 and group 1 from 1608.

*Refits*
- A decision every 21 slots from slot 600, as for the books: 68 decisions on dev (600–2007) and 22 in the sealed run (2028–2469).
- At each decision, each try is fitted on its window and calls the slots until the next decision.

*The four models (all unweighted: every row counts once)*
- **Pooled ridge:** a straight-line fit of the label on S and T, standardized, with one set of numbers for every allocation. Penalty 1,000; the constant isn't penalized.
- **Hierarchical (Bayesian):** a straight-line fit of the label on S.
  - **Per allocation:** each allocation gets its own number for four things: the constant (how often its moves continue), s (how that differs after up and down days, i.e. its drift), the size of today's move, and days 2–5.
  - **Per group:** the group's move gets one number per group.
  - **The pull:** each allocation's numbers are pulled toward its group's numbers.
    - An allocation keeps the share spread² ÷ (spread² + noise²) of its own difference from the group.
    - Noise is the standard error of its own number, fitted on its rows alone.
    - Spread is how much the group's allocations really differ: the spread of their numbers minus their noise, at least 0, measured in the window.
    - 22 does the same thing with a fixed 600 rows.
  - Solved directly; no sampler.
- **LightGBM:** inputs S, T and F.
  - Binary objective; 16 leaves, depth 4, at least 3,000 rows per leaf, L2 20, 70% of rows and of columns per tree, learning rate 0.05, 200 rounds.
  - Seeds 0, 1 and 2, with probabilities averaged.
- **XGBoost:** the same inputs and trees.
  - Binary logistic; depth 4, min_child_weight 750 (about 3,000 rows), lambda 20, 70% of rows and of columns per tree, learning rate 0.05, 200 rounds, histogram method.
  - Seeds 0, 1 and 2, with probabilities averaged.
- **Where the tree settings come from:** they're close to lucaspaulien's hand-set ones. His validation covered all of train, which includes our sealed dates (diluted).
- **Tries:** 4 models × 2 windows = 8.

*The floor*
- Each try also runs at two neighbouring settings:
  - ridge: penalty 100 and 10,000;
  - hierarchical: the spread halved and doubled;
  - LightGBM and XGBoost: 100 and 400 rounds.
- A try's floor is its lowest excess Sharpe of the three. The written setting is the one that goes on.

*The dev exam (the ticket into the freeze)*
- **Graded on** slots 600–2015, as in step 3.
- **Reported for each try and setting:**
  - accuracy, plus the points and Sharpe of the excess over `sign(RET_1)`;
  - t;
  - results by third (slots 600–1071, 1072–1543, 1544–2015) and by group;
  - the correlation with always 1;
  - the share of rows flipped, and the share of flips that were right.
- **A try passes when its floor:**
  - beats 95% of 1,000 placebos. Each placebo flips the sign of every try's daily excess at random per 30-slot block, using the same flips for every try, and keeps the best floor across all logged tries. This is the sweep's rule: each try raises the bar.
  - has a t of at least 2.
- **What counts as a try:** every model run on dev is a logged try. A change of model, input, setting or window after the first run is a new try. Fixing a bug so the code does what is written is not.
- **The decay check (report only):** the 120 test dates are spread out (none is within 8 days of another), so one fixed model calls dates that likely span years.
  - Each model fitted at a dev decision also calls every later dev slot.
  - Its excess over `sign(RET_1)` is reported by the model's age, in half-year bands (0–125 slots, 126–251, and so on), averaged over the models that reach that age.

*The test*
- After slot 2485, the pick is fitted once more on its window ending at slot 2485, with T from that same window.
- A test row's S and F come from its own 20 days and the other rows on its `TS`.
- Its `ALLOCATION` looks up its T. An allocation missing from the window gets its group's values.

*Extra tries (Kiran, 13 Dec; written before they ran, after the lock-in)*
- **Why:** to see how the training window and a blend of two models change the results. They're information only: the pick is locked in (step 4), and nothing here changes it.
- **New windows:** 20, the 20 slots before the decision, and 120, the 120 slots before it.
- **The blend:** the average of the pooled ridge's and the hierarchical model's probabilities, from their fits on the same window: P = (P_ridge + P_hier) ÷ 2. Equal weights, nothing fitted. The call follows P as for any model.
  - Its three settings pair the two models by pull: less pull (penalty 100, the spread doubled), as written (penalty 1,000, the spread as measured) and more pull (penalty 10,000, the spread halved).
- **Tries (6):** ridge and hierarchical on 20 and on 120, each at its three settings, and the blend on 600 and on 120. With the 8 from 12 Dec, 14 tries are logged.
- **Everything else as written:** the inputs (T keeps its 600-row pull), the late-group rule (600 slots of the group's history, so the graded rows are the same), a refit every 21 slots, the exam and the decay check.
- **Judging:** each extra try against the placebo bar over all 14 logged tries. The 12 Dec tries are judged against that bar too, as information.
- **Not run (Kiran):** 300 slots (20, 120, 600 and all already span the range, and nearby windows would be tuning), and the blend on all.

**Step 4 · The pick (Kiran, 12 Dec; replaces v2's step 4; locked in 13 Dec)**
- **Locked in (Kiran, 13 Dec, before the extra tries ran):** the pick is ridge_600 at its written setting (penalty 1,000). Choosing among tries after more runs would be overfitting, so nothing run after this changes it.
  - Its ticket into the freeze is the dev exam it was chosen on: 12 Dec, 8 logged tries, placebo bar +0.91, 996 of 1,000 beaten, t 3.15.
  - The sealed walk-forward runs ridge_600 and the yardsticks (Kiran confirmed, 13 Dec).
  - **Report only (Kiran, 13 Dec, after the first freeze and before the sealed run):** it also runs the other tries that passed a dev exam, to see whether they survive. They are ridge_all, hier_600 and hier_all (the 12 Dec exam) and ens_600 (the bar over all 14 logged tries), each at its written setting. ens_600's P is the mean of ridge_600's and hier_600's. They're never picked and don't call the test rows. One survives if it passes the pick's test: excess Sharpe above 0 and correlation with always 1 under 0.5. The report sets every line's dev and sealed numbers side by side (accuracy, points, excess Sharpe and t), with its placebos, its correlation with always 1, whether it survives and which dev exams it passed (Kiran, 13 Dec).
  - ridge_600 calls the test rows if its sealed excess Sharpe is above 0 and its correlation with always 1 is under 0.5. Otherwise the submission is `sign(RET_1)` (Kiran confirmed, 13 Dec).
- **Reporting:** ridge_600, the report-only tries and every yardstick, with t and the placebo as information, each beside its dev numbers. The yardsticks are `sign(RET_1)`, always 1, Ball at 1.2 and the fallback switch alone.
- **The clean test:** with nothing picked on the sealed block, its number is a clean test of ridge_600. The 120 test dates are the last one, as the firm's year was in aggTrades.
- **Replaced by the lock-in (12 Dec, kept for the record):** the candidates were the tries that passed the dev exam, each at its written setting, and the pick was the candidate with the highest sealed excess Sharpe among those with an excess Sharpe above 0 and a correlation with always 1 under 0.5. If no try passed or none qualified, the submission was `sign(RET_1)`.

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
- **Status (Kiran, 12 Dec): not used.** The models train unweighted, with every row counted once, and there is no weighted-against-unweighted check.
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
5. (done 12 Dec) v2 of steps 2–4, after Kiran's rule-by-rule review. The PC's unpushed step 2 (v1) was dropped; step 2 is rebuilt on the laptop.
6. (done 12 Dec) Step 2: the grid at each decision on dev, for the real series and 10 coin-flip copies (`grid.py`). Reading: `results/grid_report.md`.
7. (done 12 Dec) Step 3: the agreement table (X = 90%, `agreement.py`), then the books, the twenty-four combinations on the development walk-forward, and the four ways to judge luck (`books.py`). Reading: `results/books_report.md`.
   - Nothing clearly beats `sign(RET_1)` on dev. The best, Ball at 1.2 (weighted, stops off, fallback on), has an excess Sharpe of +0.46 (t 1.1), losing in the first two thirds of dev. The fallback switch alone, with no books, does as well (+0.53, t 1.3). A loses to `sign(RET_1)` (down to −1.1).
   - False-pass rates on no-edge books: none 49%, the luck test 92% (the copies' books lose to `sign(RET_1)`, so the bar is low), the t-stat 7% (2–8% by book), the placebo 8.5% (about 6% on fresh placebos). Nothing passes the t-stat or the placebo.
8. (12 Dec) No freeze after step 3. Kiran's choices: the models go beside the books (rules 1, 3, 4 and 6; "The models"), and the books become yardsticks.
9. (done 12 Dec) The models in code: S, T, the four models, the dev walk-forward, the dev exam and the decay check (`models.py`), with checks on made-up data (`test_models.py`, 17 checks).
10. (done 12 Dec) The dev run: 8 tries, each at three settings, all logged. Reading: `results/models_report.md`.
   - 4 of 8 pass the dev exam (placebo bar +0.91): ridge_600 (floor +1.32, t 3.15), ridge_all (+1.24, t 2.96), hier_600 (+0.94, t 2.24) and hier_all (+1.23, t 2.94). At their written settings they gain +0.35 to +0.40 points over `sign(RET_1)` (excess Sharpe +1.20 to +1.55), against +0.17 for the best book (Ball at 1.2, excess Sharpe +0.46).
   - LightGBM and XGBoost fail: they get worse with more rounds (floors −0.30 to +0.24).
   - Most of the gain is in group 3. About 70% of the flips turn a down call into an up call, for allocations that tend to rise (drift). The edge shrinks slowly with the model's age: about +0.3 points in its first half-year, +0.15 to +0.23 three years on.
   - (13 Dec) Kiran locked in ridge_600 (step 4). Then six extra tries ran for information ("Extra tries" in "The models"; `results/models_extra_report.md`).
   - Shorter windows lose to `sign(RET_1)`: ridge −0.59 points on 20 slots, −0.27 on 120, +0.39 on 600 and +0.35 on all; hierarchical −0.66, −0.04, +0.40 and +0.39. On 20 slots the models flip more rows (26–31%) and get only 48.9% of the flips right: what one window learns reverses in the next.
   - The blend on 600 is about level with ridge_600: +0.42 points, excess Sharpe +1.37 (t 3.28), floor +1.22 against ridge_600's +1.32. The two models' calls agree on 90% of rows. The blend on 120 is level with `sign(RET_1)`.
   - The bar over all 14 logged tries is +1.10 (it was +0.91 over 8). ridge_600 still beats 992 of 1,000, and ridge_all, hier_all and ens_600 pass; hier_600 drops out (901).
11. (done 13 Dec) Freeze: the pick (ridge_600), the report-only tries, the yardsticks, and the SHA-256 of the code and every setting go into CLAUDE.md ("Freeze", below).
   - (13 Dec) First made at commit 90615ad. Then, before the sealed run opened, Kiran added the report-only tries to it and a table of every line's dev and sealed numbers side by side to its report. `sealed.py` changed, so the freeze was redone after commit f90b3db. 18 checks pass (`test_sealed.py`), and the dry run matches the dev runs (all five model lines within 3e-08 at decision 2007).
   - (12 Dec) The code for items 12 and 13 is written and checked: `sealed.py`, with 14 checks on made-up data (`test_sealed.py`). Its dry run on a dev stand-in matches the dev runs exactly: the grid at decisions 1923–2007 (570 lines), the books' members there (242), and each candidate's calls at decision 2007 (within 3e-08).
   - (13 Dec) `sealed.py` now runs the locked-in pick alone (ridge_600) beside the yardsticks. Its 14 checks pass, and the dry run matches the dev runs as before (ridge_600 within 3e-08).
12. (done 13 Dec) The sealed walk-forward, run once, for the pick (ridge_600), the report-only tries and the yardsticks; step 4's gate decides the submission. Reading: `results/sealed_report.md`.
   - Run once with Kiran's go, from commit 82cf3c3 (1.5 min). Every check against the dev runs matched: the grid, the books' members, and all five model lines within 3e-08.
   - ridge_600 passed the gate: +0.37 points over `sign(RET_1)` (51.97% against 51.60%; dev +0.39), excess Sharpe +1.50, t 2.02, 996 of 1,000 placebos, correlation with always 1 0.12. Both halves gained (+0.73, +2.31). By group: g1 +0.06, g2 −0.13, g3 +0.59, g4 +1.02 points.
   - All four report-only tries survive: ens_600 +0.50 points (excess Sharpe +1.58, t 2.12), hier_600 +0.50 (+1.31), hier_all +0.37 (+1.36) and ridge_all +0.26 (+0.89).
   - The yardsticks: Ball at 1.2 −0.20 points (dev +0.17), the fallback switch alone +0.05, always 1 −1.44.
   - Kiran kept ridge_600 after the run (13 Dec). ens_600's lead is noise: its extra daily P&L over ridge_600 has t +1.03 on the sealed block (+1.00 on dev), and the two lines' daily P&L correlate 0.94. Switching after the run would have been picking on the sealed block.
13. (submitted 13 Dec) Call the test rows with the pick and write the submission file (`ROW_ID,prediction`, 31,870 rows, in X_test's order). Kiran submits it and selects it by hand.
   - `submission_sealed.csv`: ridge_600 fitted once more on slots 1886–2485, then its calls. It changes 25.6% of `sign(RET_1)`'s calls (25.8% on the sealed block), with 56.0% up calls. SHA-256 187ca9a4a8059ab6f5936e40d0ca2ded98a61883b951b238ccc47340b94347c6.
   - Public scores (13 Dec, on 15,935 rows): ridge_600 0.5062 (8,066 right), `sign(RET_1)` 0.5064 (8,070; `submission_sign_ret1.csv`, a yardstick), all 1s 0.5033 (8,020) and QRT's LightGBM 0.5079.
     - These dates were bad for "tomorrow repeats today": `sign(RET_1)` leads always 1 by only 0.31 points (sealed: 1.44).
     - ridge_600 is level with `sign(RET_1)`, 4 rows behind. The two files differ on about 4,000 of these rows. In the dev and sealed walk-forwards, ridge_600 fell behind `sign(RET_1)` in 10–22% of 120-date samples.
     - The pick stays (rule 3). Kiran selected it by hand (13 Dec).
14. (written 13 Dec; updated 17 Dec) The write-up (method only, crediting the two repos): `README.md`, in Kiran's voice, with the results kept (Kiran). Private score (17 Dec): ridge_600 0.5095, rank 1,647, above QRT's benchmark (0.5091, rank 1,684). The site shows a private score only for the selected submission. The credits say Kiran designed the pipeline from start to finish and Claude Code helped write the code (Kiran, 17 Dec).

The 8 Dec plan (folds, V1–V4) got as far as its rerun (branch `walk-forward-fix`), and both of its runs picked V1. Its steps were:
1. The scoring script and the baselines.
2. The 7 Dec in-sample run.
3. The walk-forward, and its rerun with the fixes.

## Freeze
Plan item 11, redone with Kiran's go (13 Dec) after commit f90b3db. The first freeze (commit 90615ad) ran ridge_600 alone; before the sealed run opened, Kiran added the report-only tries and the dev-against-sealed table (step 4), so `sealed.py` changed and two inputs joined the frozen files. Nothing below changes after this. `python sealed.py --open-sealed` (plan item 12) runs only while every file in the table matches its SHA-256, and only once: it stops if `results/sealed_report.md` exists.
- **The pick:** ridge_600, the pooled ridge on the 600 slots before each decision, at penalty 1,000, locked in (step 4). Its ticket is the 12 Dec dev exam: floor +1.32, t 3.15, 996 of 1,000 placebos (992 against the bar over all 14 logged tries).
- **The sealed walk-forward:** ridge_600, refitted at the 22 sealed decisions (2028, 2049, …, 2469), each fit calling the 21 slots after it. Graded on slots 2036–2485.
- **Report only, never picked and with no test calls:** ridge_all, hier_600, hier_all and ens_600 (the mean of ridge_600's and hier_600's P), the other tries that passed a dev exam, each at its written setting and refitted the same way. One survives if its sealed excess Sharpe is above 0 and its correlation with always 1 is under 0.5. The report sets every line's dev and sealed numbers side by side.
- **The yardsticks, never picked:** `sign(RET_1)`, always 1, Ball at 1.2 (B, uncapped, floor 1.2, weighted, stops off, fallback on; books from decision 1923) and the fallback switch alone.
- **The gate for the test:** ridge_600 calls the test rows if its sealed excess Sharpe is above 0 and its correlation with always 1 is under 0.5. Otherwise the submission is `sign(RET_1)`.
- **The test:** ridge_600 fitted once more on slots 1886–2485, with T from those slots, then its calls on the 31,870 test rows. The file is `submission_sealed.csv` (`ROW_ID,prediction`, in X_test's order). Kiran submits it and selects it by hand.
- **Every other setting** is in the frozen code (each file's docstring lists its DEFAULT choices) and in the rules above. `models.py` here is the file that ran the extra tries (its SHA-256 is in the try log).

SHA-256 of every file the sealed run reads (`python sealed.py --hashes`):

```
3e75530b3a75f3dc4e000b79d7ae9b1d0cb05fac935dbf362f2b0049d9f003a4  sealed.py
198ee835f8b3adb64925368d3831e20466ee427ab0692501f4c20b83568da536  models.py
192f3085f184f2349977463384f50bb3f754bf8a8f5dc2f26e3ec80ef0cabba2  grid.py
e244b032ba80219cbb04f77a83623bed8939ca87d13cf500de32779f2217b2a0  books.py
2b62f46e500184db2fa251cdc6d4e424f84692d364fa676a0aae6bb154dae793  agreement.py
216d83444594b338464d378c7a07391142da5f00d48c55a7271d2aac5971f3d7  features.py
9ad09c27f86f752d488dbe4a17d22460428f5e67f0e60fc2652e7a620f7f3aa6  scoring.py
9d2e144074b1e4fa119d3e7676199559abb2051a694bfaf16d5c61e7875a357c  screen.py
d71ffdd2e44ebc4921502c70efed6892299f2dce814ab79bbfdc327dd6ebe2a2  screen_pairs.py
e5d71bfd38acb198b25ebfad562dcc937d3d15e7797e6cf4e99151dca9325d64  qrt_date_order.csv
f584329b2da434d4e20d1032afda8556d3cf2e0c1f6465bd9eea70fb5751fa79  results/screen_singles.csv
808ec4d4340d43cdb73c367d7ab5175ebe4f1bc9d8ebfffb609ee00169db662b  results/screen_pairs_written.csv
38aafabc7a77d2fbb64376e31e076bcbf49b452f4a1504360c60206e782ad853  results/screen_pairs_sweep.csv
24ef79e35ceb5b8149045ecb5237b35fb707c043c5781aebce20328166b14f88  results/grid_series.csv
19eea936a1d13e01f335ba324c59578c5e53217974e97237b612ea8730202b65  results/books_members.csv
4cadfa640569745ee9d8b3c7aeaad2640eb95c56f0c6b7a92abd669fc29ffd74  results/books_daily.csv
46280107089e7e2fdd35c70d22ed0f30f1722bdbfd561aa0f882191dc643fdef  results/models_exam.csv
7826243a74a3d2171adf174b7fb04c505ef2d7734715a1249cdd08a00817e886  results/models_extra_exam.csv
ac54b596e27959ca60b67d4e919452570bdb6484c915139ad2f468f2a78b300e  results/models_extra_verdict.csv
470c21b653413d35d96fa0d85cd9161a5da19d085d8f3341b5b735bd8654189e  X_train_9xQjqvZ.csv
1b8800fdd1871fab5ab138b2f4aea2069d175995f83f3143ac8b8d1c38bba05b  y_train_Ppwhaz8.csv
d2577a81643f8a99b7d48aea16b34d3591c0efed2422109ea9da5bb594419ab9  X_test_1zTtEnD.csv
```

## Machine
Home PC: Ryzen 9 7900 (12 cores), 32 GB RAM. Laptop: Ryzen 7, 16 GB RAM. Both Windows. Python with pandas, numpy and scipy; lightgbm 4.7.0, xgboost 3.4.1 and scikit-learn 1.9.1 for the models (12 Dec). Run the null tests in parallel with one worker per physical core (Task Manager → Performance → CPU → Cores). Long runs can go overnight, plugged in, with sleep turned off.
