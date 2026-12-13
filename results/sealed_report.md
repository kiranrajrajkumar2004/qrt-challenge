# The sealed walk-forward and step 4's pick

The embargo and the sealed block, opened once (rule 2) after the freeze. Made by `python sealed.py --open-sealed`: every frozen file matched the freeze table in CLAUDE.md (22 files).

- Graded on slots 2036-2485: 456 dates, 118,560 rows. Rules: CLAUDE.md, "Restart" (the calendar, "The models" and step 4); the choices it leaves open are in `sealed.py`'s docstring.
- The pick, locked in before the freeze (step 4): ridge_600 at its written setting (penalty 1,000), refitted at the 22 sealed decisions (2028, 2049, ..., 2469), each fit calling the 21 slots after it.
- Report only, never picked and with no test calls (Kiran, 13 Dec): ridge_all, hier_600, hier_all, ens_600, the other tries that passed a dev exam, refitted the same way at their written settings (ens_600: the mean of ridge_600's and hier_600's P). One survives if it passes the pick's test: excess Sharpe above 0 and correlation with always 1 under 0.5.
- Yardsticks, never picked: `sign(RET_1)`, always 1, Ball at 1.2 (weighted, stops off, fallback on: books from the 27 decisions 1923-2469) and the fallback switch alone.
- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252); t: mean / sd x sqrt(dates). Points: the accuracy minus `sign(RET_1)`'s, x 100.
- ridge_600 calls the test rows if its excess Sharpe here is above 0 and its correlation with always 1 is under 0.5. Otherwise the submission is `sign(RET_1)`.

## The pick, the report-only tries and the yardsticks

| line | accuracy | points | excess Sharpe | t | Sharpe | corr. with always 1 | excess Sharpe by half | points by group (1/2/3/4) | up calls | flipped | flips right | placebos beaten | survives |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_600 (pick) | 51.97% | +0.37 | +1.50 | +2.02 | 4.33 | 0.12 | +0.73 / +2.31 | +0.06 / -0.13 / +0.59 / +1.02 | 57.4% | 25.8% | 50.7% | 996 of 1,000 | yes |
| ridge_all (report only) | 51.86% | +0.26 | +0.89 | +1.19 | 4.20 | 0.18 | +1.18 / +0.56 | -0.51 / +0.18 / +0.31 / +1.12 | 58.4% | 18.3% | 50.7% | 837 of 1,000 | yes |
| hier_600 (report only) | 52.10% | +0.50 | +1.31 | +1.77 | 4.71 | 0.11 | +1.41 / +1.21 | +0.58 / -0.48 / +1.31 / +0.58 | 57.0% | 34.4% | 50.7% | 985 of 1,000 | yes |
| hier_all (report only) | 51.97% | +0.37 | +1.36 | +1.83 | 4.36 | 0.21 | +1.84 / +0.78 | +0.49 / -0.10 / +0.47 / +0.64 | 58.4% | 22.1% | 50.8% | 973 of 1,000 | yes |
| ens_600 (report only) | 52.10% | +0.50 | +1.58 | +2.12 | 4.71 | 0.12 | +1.22 / +1.94 | +0.52 / -0.28 / +0.93 / +0.86 | 57.7% | 29.9% | 50.8% | 994 of 1,000 | yes |
| sign(RET_1) | 51.60% | +0.00 | +0.00 | +0.00 | 3.52 | 0.06 | +0.00 / +0.00 | +0.00 / +0.00 / +0.00 / +0.00 | 50.9% | 0.0% | - | 0 of 1,000 | - |
| always 1 | 50.16% | -1.44 | -2.19 | -2.94 | 0.23 | 1.00 | -1.70 / -2.62 | -3.37 / -2.22 / +1.44 / -1.64 | 100.0% | 49.1% | 48.5% | 8 of 1,000 | - |
| Ball at 1.2 | 51.40% | -0.20 | -0.39 | -0.53 | 3.16 | 0.18 | -0.73 / +0.03 | +0.06 / -1.13 / +0.52 / -0.25 | 55.0% | 32.9% | 49.7% | 268 of 1,000 | - |
| fallback switch alone | 51.65% | +0.05 | +0.14 | +0.19 | 3.56 | 0.18 | -0.80 / +1.28 | +0.00 / -0.08 / +0.28 / +0.00 | 57.6% | 21.3% | 50.1% | 567 of 1,000 | - |

Halves: slots 2036-2260 and 2261-2485. Placebos beaten (information only): of 1,000 sign flips of the line's own daily excess per 30-slot block.

## The pick

- Qualifies (excess Sharpe above 0, correlation with always 1 under 0.5): ridge_600.
- **The pick: ridge_600**, excess Sharpe +1.50 (t +2.02), +0.37 points over `sign(RET_1)`.

## Dev against sealed: does each pass survive?

Each line on the development walk-forward (slots 600-2015) and here, side by side (dev / sealed). The model lines are at their written settings, refitted the same way in both. A model line survives if it passes the pick's test here: excess Sharpe above 0 and correlation with always 1 under 0.5. Only the pick calls the test rows.

| line | dev exams passed | accuracy, dev / sealed | points, dev / sealed | excess Sharpe, dev / sealed | t, dev / sealed | placebos beaten, sealed | corr. with always 1, sealed | survives |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_600 (pick) | both | 52.06% / 51.97% | +0.39 / +0.37 | +1.32 / +1.50 | +3.15 / +2.02 | 996 of 1,000 | 0.12 | **yes** |
| ridge_all (report only) | both | 52.02% / 51.86% | +0.35 / +0.26 | +1.32 / +0.89 | +3.17 / +1.19 | 837 of 1,000 | 0.18 | **yes** |
| hier_600 (report only) | 12 Dec only | 52.07% / 52.10% | +0.40 / +0.50 | +1.20 / +1.31 | +2.87 / +1.77 | 985 of 1,000 | 0.11 | **yes** |
| hier_all (report only) | both | 52.06% / 51.97% | +0.39 / +0.37 | +1.55 / +1.36 | +3.71 / +1.83 | 973 of 1,000 | 0.21 | **yes** |
| ens_600 (report only) | 14-try bar only | 52.09% / 52.10% | +0.42 / +0.50 | +1.37 / +1.58 | +3.28 / +2.12 | 994 of 1,000 | 0.12 | **yes** |
| sign(RET_1) | - | 51.67% / 51.60% | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 | 0 of 1,000 | 0.06 | - |
| always 1 | - | 50.76% / 50.16% | -0.91 / -1.44 | -1.65 / -2.19 | -3.96 / -2.94 | 8 of 1,000 | 1.00 | - |
| Ball at 1.2 | - | 51.84% / 51.40% | +0.17 / -0.20 | +0.46 / -0.39 | +1.10 / -0.53 | 268 of 1,000 | 0.18 | - |
| fallback switch alone | - | 51.82% / 51.65% | +0.16 / +0.05 | +0.53 / +0.14 | +1.26 / +0.19 | 567 of 1,000 | 0.18 | - |

- Survive: 5 of 5 model lines (ridge_600, ridge_all, hier_600, hier_all, ens_600).
- Dev exams passed: the 12 Dec exam (8 logged tries) and the bar over all 14 logged tries (13 Dec). "12 Dec only" failed the 14-try bar; "14-try bar only" first ran on 13 Dec.
- Over 456 graded dates, a t of 2 needs an excess Sharpe of about 1.49 (2 x sqrt(252 / dates)); over dev's 1,441 it took about 0.84. The dev numbers were seen before the freeze; the sealed ones are the test.

## The test

- ridge_600 fitted once more at slot 2486 on slots 1886-2485 (158,094 training rows), T from that window.
- 31,870 test rows on 120 dates. Calls against `sign(RET_1)`: 25.6%; up calls: 56.0%. By group (against / up): g1 11.8% / 48.5%; g2 20.1% / 61.7%; g3 44.7% / 69.1%; g4 25.7% / 44.3%.
- The file: `submission_sealed.csv` (ROW_ID,prediction; 1 up, 0 down; X_test's order), SHA-256 187ca9a4a8059ab6f5936e40d0ca2ded98a61883b951b238ccc47340b94347c6.
- Kiran submits it and selects it by hand (Submissions tab, "Select").

## Checks against the dev runs

- the grid at the dev decisions 1923-2007 against results/grid_series.csv: 570 lines, all equal.
- the books' members there against results/books_members.csv (stops not compared): 242 lines, all equal.
- the model lines fitted here at decision 2007 against the dev runs: ridge_600 2,064 rows, largest difference 3.0e-08, ridge_all 2,064 rows, largest difference 3.0e-08, hier_600 2,064 rows, largest difference 3.0e-08, hier_all 2,064 rows, largest difference 3.0e-08, ens_600 2,064 rows, largest difference 3.0e-08.

## Notes

- The fallback switch's choices at the decisions (sign(RET_1) / always 1 / minus sign(RET_1)): g1 27 / 0 / 0; g2 19 / 8 / 0; g3 0 / 15 / 12; g4 27 / 0 / 0.
- ridge_600, standardized numbers (median over the sealed decisions): size +0.0085, days2_5 +0.0003, group_move +0.0070, s +0.0004, ft22 +0.0109, drift +0.0110.

Run time: 1.5 min (numpy 2.5.5, pandas 3.1.2). Files: sealed_lines.csv (each line's numbers), sealed_daily.csv (the graded dates' daily P&L), sealed_grid_series.csv and sealed_members.csv (the books), sealed_fits.csv (each model fit), sealed_test_calls.csv (each test row's call).
