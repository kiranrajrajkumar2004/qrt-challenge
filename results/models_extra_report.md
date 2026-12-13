# The extra tries on the development walk-forward (13 Dec)

Dev only, graded on slots 600-2015 (1,441 dates, 351,010 rows), the same rows as on 12 Dec. Rules: CLAUDE.md, "The models" ("Extra tries"). **Information only:** the pick is locked in (ridge_600, step 4), and nothing here changes it. Made by `python models.py --extra` (models.py SHA-256 198ee835f8b3adb6...).

- New windows: the 20 and the 120 slots before each decision. Everything else is as on 12 Dec: the inputs (T keeps its 600-row pull), a refit every 21 slots, and late groups (model calls from decision 1608 for group 1, 1104 for group 2, 600 for group 3, 1146 for group 4).
- The blend: (P_ridge + P_hier) / 2 from the two fits on the same window. Its settings: less pull (penalty 100, spread x2), as written (penalty 1,000, spread x1) and more pull (penalty 10,000, spread x0.5).
- The placebo bar is now the best floor over all 14 logged tries: +1.10 (on 12 Dec, over 8 tries: +0.91). Every logged try is judged against it below, as information. ridge_600's ticket into the freeze is its 12 Dec exam.
- Check: the blend on 600 refits ridge_600 and hier_600, and they match the 12 Dec run (largest differences: ridge_600 probabilities 0.0e+00, daily excess 0.0e+00, decay 0.0e+00; hier_600 probabilities 0.0e+00, daily excess 0.0e+00, decay 0.0e+00).

## The exam: every logged try against the new bar

| try | run | floor (excess Sharpe) | at setting | t at the floor | placebos beaten | passes | passed on 12 Dec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_600 | 12 Dec | +1.32 | penalty 1,000 | +3.15 | 992 of 1,000 | yes | yes |
| ridge_all | 12 Dec | +1.24 | penalty 10,000 | +2.96 | 983 of 1,000 | yes | yes |
| hier_600 | 12 Dec | +0.94 | spread x2 | +2.24 | 901 of 1,000 | no | yes |
| hier_all | 12 Dec | +1.23 | spread x2 | +2.94 | 983 of 1,000 | yes | yes |
| lgbm_600 | 12 Dec | -0.30 | 400 rounds | -0.73 | 16 of 1,000 | no | no |
| lgbm_all | 12 Dec | +0.10 | 400 rounds | +0.25 | 169 of 1,000 | no | no |
| xgb_600 | 12 Dec | -0.26 | 400 rounds | -0.61 | 20 of 1,000 | no | no |
| xgb_all | 12 Dec | +0.24 | 400 rounds | +0.57 | 259 of 1,000 | no | no |
| ridge_20 | 13 Dec | -1.61 | penalty 10,000 | -3.86 | 0 of 1,000 | no | - |
| hier_20 | 13 Dec | -1.59 | spread x2 | -3.80 | 0 of 1,000 | no | - |
| ridge_120 | 13 Dec | -0.80 | penalty 100 | -1.90 | 0 of 1,000 | no | - |
| hier_120 | 13 Dec | -0.21 | spread x0.5 | -0.51 | 27 of 1,000 | no | - |
| ens_600 | 13 Dec | +1.22 | penalty 100, spread x2 | +2.92 | 981 of 1,000 | yes | - |
| ens_120 | 13 Dec | -0.23 | penalty 10,000, spread x0.5 | -0.55 | 26 of 1,000 | no | - |

1 of 6 extra tries pass against the bar over all 14 logged tries.

## The linear tries side by side (written settings)

| try | accuracy | points | excess Sharpe | t | excess Sharpe by third | flipped | flips right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_20 | 51.08% | -0.59 | -1.46 | -3.49 | -0.09 / -1.82 / -1.91 | 25.6% | 48.9% |
| ridge_120 | 51.40% | -0.27 | -0.77 | -1.85 | +1.16 / -1.01 / -1.51 | 18.8% | 49.3% |
| ridge_600 | 52.06% | +0.39 | +1.32 | +3.15 | +1.36 / +1.18 / +1.53 | 16.6% | 51.2% |
| ridge_all | 52.02% | +0.35 | +1.32 | +3.17 | +1.54 / +2.38 / +0.22 | 13.4% | 51.3% |
| hier_20 | 51.01% | -0.66 | -1.46 | -3.49 | -1.23 / -2.15 / -1.21 | 31.0% | 48.9% |
| hier_120 | 51.63% | -0.04 | -0.11 | -0.27 | +0.70 / -0.26 / -0.33 | 25.2% | 49.9% |
| hier_600 | 52.07% | +0.40 | +1.20 | +2.87 | +1.62 / +0.92 / +1.34 | 19.4% | 51.0% |
| hier_all | 52.06% | +0.39 | +1.55 | +3.71 | +1.68 / +2.25 / +0.93 | 14.9% | 51.3% |
| ens_120 | 51.67% | -0.00 | -0.01 | -0.02 | +0.94 / -0.06 / -0.35 | 21.9% | 50.0% |
| ens_600 | 52.09% | +0.42 | +1.37 | +3.28 | +1.49 / +1.24 / +1.55 | 17.8% | 51.2% |

## Each extra try at each setting

| try | setting | accuracy | points | excess Sharpe | t | excess Sharpe by third | points by group (1/2/3/4) | excess Sharpe by group (1/2/3/4) | corr. with always 1 | flipped | flips right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_20 | penalty 100 | 51.06% | -0.61 | -1.50 | -3.59 | -0.44 / -1.88 / -1.82 | -1.06 / -0.64 / -0.04 / -0.86 | -1.53 / -0.80 / -0.04 / -1.04 | 0.14 | 26.8% | 48.9% |
| ridge_20 | penalty 1,000 (written) | 51.08% | -0.59 | -1.46 | -3.49 | -0.09 / -1.82 / -1.91 | -1.10 / -0.65 / +0.12 / -0.90 | -1.59 / -0.84 / +0.14 / -1.11 | 0.14 | 25.6% | 48.9% |
| ridge_20 | penalty 10,000 | 51.08% | -0.59 | -1.61 | -3.86 | -0.05 / -2.00 / -2.09 | -1.07 / -0.64 / +0.22 / -1.06 | -1.65 / -0.92 / +0.31 / -1.46 | 0.14 | 19.2% | 48.5% |
| hier_20 | spread x0.5 | 51.03% | -0.64 | -1.40 | -3.35 | -0.94 / -2.08 / -1.26 | -0.63 / -0.62 / -0.13 / -1.21 | -0.85 / -0.73 / -0.12 / -1.41 | 0.12 | 30.6% | 49.0% |
| hier_20 | spread x1 (written) | 51.01% | -0.66 | -1.46 | -3.49 | -1.23 / -2.15 / -1.21 | -0.70 / -0.54 / -0.26 / -1.18 | -0.94 / -0.64 / -0.25 / -1.39 | 0.11 | 31.0% | 48.9% |
| hier_20 | spread x2 | 50.97% | -0.70 | -1.59 | -3.80 | -1.66 / -2.08 / -1.35 | -0.75 / -0.67 / -0.27 / -1.17 | -1.00 / -0.81 / -0.26 / -1.40 | 0.11 | 31.6% | 48.9% |
| ridge_120 | penalty 100 | 51.38% | -0.28 | -0.80 | -1.90 | +1.24 / -1.04 / -1.58 | -0.29 / -0.40 / +0.52 / -1.03 | -0.63 / -0.67 / +0.82 / -1.55 | 0.22 | 19.2% | 49.3% |
| ridge_120 | penalty 1,000 (written) | 51.40% | -0.27 | -0.77 | -1.85 | +1.16 / -1.01 / -1.51 | -0.28 / -0.39 / +0.52 / -1.00 | -0.62 / -0.66 / +0.83 / -1.51 | 0.22 | 18.8% | 49.3% |
| ridge_120 | penalty 10,000 | 51.46% | -0.20 | -0.70 | -1.66 | +1.18 / -0.74 / -1.45 | -0.11 / -0.31 / +0.44 / -0.87 | -0.26 / -0.57 / +0.80 / -1.43 | 0.20 | 15.6% | 49.3% |
| hier_120 | spread x0.5 | 51.58% | -0.09 | -0.21 | -0.51 | +0.68 / -0.47 / -0.39 | -0.39 / -0.01 / +0.37 / -0.45 | -0.65 / -0.01 / +0.39 / -0.67 | 0.23 | 24.5% | 49.8% |
| hier_120 | spread x1 (written) | 51.63% | -0.04 | -0.11 | -0.27 | +0.70 / -0.26 / -0.33 | -0.33 / -0.03 / +0.45 / -0.34 | -0.57 / -0.04 / +0.49 / -0.49 | 0.20 | 25.2% | 49.9% |
| hier_120 | spread x2 | 51.63% | -0.04 | -0.13 | -0.32 | -0.04 / -0.10 / -0.21 | -0.27 / +0.06 / +0.37 / -0.40 | -0.48 / +0.08 / +0.43 / -0.55 | 0.16 | 26.5% | 49.9% |
| ens_600 | penalty 100, spread x2 | 52.06% | +0.39 | +1.22 | +2.92 | +1.44 / +1.03 / +1.38 | -0.02 / +0.27 / +1.28 / -0.14 | -0.08 / +0.50 / +1.92 / -0.24 | 0.19 | 19.1% | 51.0% |
| ens_600 | penalty 1,000, spread x1 (written) | 52.09% | +0.42 | +1.37 | +3.28 | +1.49 / +1.24 / +1.55 | +0.06 / +0.25 / +1.23 / +0.02 | +0.20 / +0.49 / +1.83 / +0.03 | 0.21 | 17.8% | 51.2% |
| ens_600 | penalty 10,000, spread x0.5 | 52.07% | +0.40 | +1.35 | +3.23 | +1.55 / +1.21 / +1.51 | +0.09 / +0.29 / +1.15 / -0.07 | +0.33 / +0.60 / +1.73 / -0.12 | 0.22 | 16.2% | 51.2% |
| ens_120 | penalty 100, spread x2 | 51.70% | +0.03 | +0.06 | +0.13 | +0.61 / +0.16 / -0.24 | -0.23 / +0.07 / +0.48 / -0.29 | -0.45 / +0.10 / +0.61 / -0.43 | 0.20 | 23.1% | 50.1% |
| ens_120 | penalty 1,000, spread x1 (written) | 51.67% | -0.00 | -0.01 | -0.02 | +0.94 / -0.06 / -0.35 | -0.16 / -0.04 / +0.47 / -0.35 | -0.30 / -0.06 / +0.59 / -0.56 | 0.22 | 21.9% | 50.0% |
| ens_120 | penalty 10,000, spread x0.5 | 51.60% | -0.07 | -0.23 | -0.55 | +0.91 / -0.30 / -0.63 | -0.22 / -0.03 / +0.39 / -0.48 | -0.42 / -0.05 / +0.48 / -0.82 | 0.23 | 20.3% | 49.8% |

## The decay check (written settings; report only)

Points over `sign(RET_1)` by the model's age (slots since its decision), averaged over the models that reach the whole band; the 12 Dec rows come from results/models_decay.csv. In the test, one fit calls dates that likely span years.

| try | 0-125 | 126-251 | 252-377 | 378-503 | 504-629 | 630-755 | 756-881 | 882-1007 | 1008-1133 | 1134-1259 | 1260-1385 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_20 | -0.43 | -0.32 | -0.21 | -0.15 | -0.09 | +0.01 | +0.15 | +0.20 | +0.18 | +0.12 | +0.04 |
| ridge_120 | -0.06 | -0.13 | +0.01 | +0.02 | +0.11 | +0.10 | +0.16 | +0.16 | +0.07 | +0.10 | +0.17 |
| ridge_600 | +0.30 | +0.24 | +0.26 | +0.19 | +0.20 | +0.14 | +0.15 | +0.16 | +0.15 | +0.23 | +0.16 |
| ridge_all | +0.26 | +0.26 | +0.27 | +0.19 | +0.21 | +0.17 | +0.16 | +0.19 | +0.18 | +0.28 | +0.14 |
| hier_20 | -0.64 | -0.32 | -0.23 | -0.20 | -0.18 | +0.03 | +0.11 | +0.19 | +0.25 | +0.35 | -0.01 |
| hier_120 | -0.02 | +0.06 | +0.02 | +0.08 | +0.06 | +0.08 | +0.19 | +0.21 | +0.23 | +0.21 | +0.16 |
| hier_600 | +0.32 | +0.25 | +0.25 | +0.22 | +0.20 | +0.15 | +0.17 | +0.18 | +0.13 | +0.18 | +0.10 |
| hier_all | +0.34 | +0.29 | +0.29 | +0.23 | +0.24 | +0.22 | +0.23 | +0.23 | +0.19 | +0.22 | +0.07 |
| ens_120 | +0.01 | +0.06 | +0.04 | +0.10 | +0.11 | +0.09 | +0.18 | +0.18 | +0.15 | +0.18 | +0.13 |
| ens_600 | +0.35 | +0.26 | +0.26 | +0.20 | +0.20 | +0.14 | +0.16 | +0.16 | +0.13 | +0.18 | +0.07 |
| models | 62 | 56 | 50 | 44 | 38 | 32 | 26 | 20 | 14 | 8 | 2 |

## What the fits learned (median over the decisions)

- ridge_20, standardized numbers at penalty 1,000: size +0.0099, days2_5 -0.0021, group_move -0.0010, s +0.0040, ft22 -0.0009, drift -0.0103. Its constant (the window's share of right `sign(RET_1)` calls): median 0.5163, 0.4794 to 0.5717, below 0.5 at 11 of 68 decisions.
- hier_20, group 1: numbers constant +0.5023, s +0.0053, size +0.0564, days2_5 +0.0078, group move +0.0101; spreads constant 0.0000, s 0.0000, size 0.0000, days2_5 0.0000; allocations with their own fit 0.
- hier_20, group 2: numbers constant +0.4942, s +0.0099, size +0.0746, days2_5 -0.0294, group move -0.0203; spreads constant 0.0000, s 0.0000, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_20, group 3: numbers constant +0.4904, s +0.0078, size +0.0923, days2_5 -0.0517, group move -0.0060; spreads constant 0.0000, s 0.0000, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_20, group 4: numbers constant +0.5001, s +0.0091, size +0.0953, days2_5 -0.0276, group move -0.0218; spreads constant 0.0000, s 0.0000, size 0.0000, days2_5 0.0000; allocations with their own fit 66.
- ridge_120, standardized numbers at penalty 1,000: size +0.0118, days2_5 -0.0032, group_move +0.0007, s +0.0038, ft22 -0.0016, drift +0.0035. Its constant (the window's share of right `sign(RET_1)` calls): median 0.5165, 0.4976 to 0.5540, below 0.5 at 2 of 68 decisions.
- hier_120, group 1: numbers constant +0.5013, s +0.0016, size +0.0526, days2_5 +0.0336, group move +0.0199; spreads constant 0.0000, s 0.0185, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_120, group 2: numbers constant +0.4949, s +0.0083, size +0.1018, days2_5 -0.0064, group move -0.0062; spreads constant 0.0220, s 0.0356, size 0.0741, days2_5 0.0000; allocations with their own fit 70.
- hier_120, group 3: numbers constant +0.4928, s +0.0100, size +0.0776, days2_5 -0.0469, group move +0.0011; spreads constant 0.0000, s 0.0297, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_120, group 4: numbers constant +0.4968, s +0.0089, size +0.0899, days2_5 -0.0047, group move -0.0012; spreads constant 0.0120, s 0.0323, size 0.0000, days2_5 0.0000; allocations with their own fit 66.
- ens_120: ridge's and hier's written calls agree on 75.4% of the rows they call (49.8% to 91.6%); where either flips, both flip on 39.1% (11.8% to 78.9%).
- ens_600: ridge's and hier's written calls agree on 90.4% of the rows they call (81.0% to 95.9%); where either flips, both flip on 65.1% (51.1% to 80.0%).

## Yardsticks on the same slots

| call | Sharpe | points | excess Sharpe | t | excess Sharpe by third |
| --- | --- | --- | --- | --- | --- |
| sign(RET_1) | 3.79 | +0.00 | +0.00 | +0.00 | +0.00 / +0.00 / +0.00 |
| always 1 | 1.22 | -1.13 | -1.65 | -3.96 | -3.72 / -0.15 / -1.35 |
| Ball at 1.2 (weighted, stops off, fallback on) | 4.24 | +0.13 | +0.46 | +1.10 | -1.41 / -0.36 / +1.60 |
| fallback switch alone | 4.06 | +0.14 | +0.53 | +1.26 | -0.54 / -0.75 / +1.28 |

The books' rows come from `results/books_daily.csv`. Its `sign(RET_1)` daily P&L matches this file's to 5.0e-07.

Run time: 0.5 min. Files: results/models_extra_exam.csv (each extra try and setting), results/models_extra_verdict.csv (every logged try against the new bar), results/models_extra_decay.csv, results/models_extra_fits.csv; the extra tries joined results/models_tries.csv and results/models_daily.csv.
