# The models on the development walk-forward

Dev only, graded on slots 600-2015 (1,441 dates, 351,010 rows). Rules: CLAUDE.md, "Restart", "The models"; the choices it leaves open are in `models.py`'s docstring. Made by `python models.py` (models.py SHA-256 93b7566ccac35411...).

- Each try is one model on one window, refitted at the 68 decisions (600, 621, ..., 2007). Each fit calls the 21 slots after its decision: a row keeps `sign(RET_1)` where the model's P(continues) is 0.5 or more, and is flipped where it is below.
- Groups get model calls from decision 1608 (group 1), 1104 (group 2), 600 (group 3), 1146 (group 4); until then their rows keep `sign(RET_1)`.
- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252); t: mean / sd x sqrt(dates). Points: the accuracy minus `sign(RET_1)`'s, x 100.
- Floor: a try's lowest excess Sharpe over its three settings (the written one is the middle one).
- Pass (the ticket into the freeze): the floor beats 95% of 1,000 placebos and its t is at least 2. A placebo flips the sign of every logged try's daily excess per 30-slot block (the same flips for all) and keeps the best floor across the tries (8 logged).

## The dev exam

| try | floor (excess Sharpe) | at setting | t at the floor | placebo bar | placebos beaten | passes |
| --- | --- | --- | --- | --- | --- | --- |
| ridge_600 | +1.32 | penalty 1,000 | +3.15 | +0.91 | 996 of 1,000 | yes |
| ridge_all | +1.24 | penalty 10,000 | +2.96 | +0.91 | 993 of 1,000 | yes |
| hier_600 | +0.94 | spread x2 | +2.24 | +0.91 | 957 of 1,000 | yes |
| hier_all | +1.23 | spread x2 | +2.94 | +0.91 | 993 of 1,000 | yes |
| lgbm_600 | -0.30 | 400 rounds | -0.73 | +0.91 | 74 of 1,000 | no |
| lgbm_all | +0.10 | 400 rounds | +0.25 | +0.91 | 335 of 1,000 | no |
| xgb_600 | -0.26 | 400 rounds | -0.61 | +0.91 | 87 of 1,000 | no |
| xgb_all | +0.24 | 400 rounds | +0.57 | +0.91 | 455 of 1,000 | no |

4 of 8 tries pass.

## Each try at each setting

| try | setting | accuracy | points | excess Sharpe | t | excess Sharpe by third | points by group (1/2/3/4) | excess Sharpe by group (1/2/3/4) | corr. with always 1 | flipped | flips right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_600 | penalty 100 | 52.06% | +0.39 | +1.33 | +3.17 | +1.40 / +1.12 / +1.58 | +0.05 / +0.30 / +1.16 / -0.07 | +0.16 / +0.61 / +2.02 / -0.12 | 0.22 | 16.7% | 51.2% |
| ridge_600 | penalty 1,000 (written) | 52.06% | +0.39 | +1.32 | +3.15 | +1.36 / +1.18 / +1.53 | +0.06 / +0.29 / +1.14 / -0.06 | +0.20 / +0.59 / +1.99 / -0.11 | 0.22 | 16.6% | 51.2% |
| ridge_600 | penalty 10,000 | 52.07% | +0.40 | +1.42 | +3.39 | +1.22 / +1.28 / +1.77 | +0.05 / +0.34 / +1.09 / -0.01 | +0.18 / +0.71 / +1.98 / -0.01 | 0.22 | 15.7% | 51.3% |
| ridge_all | penalty 100 | 52.02% | +0.35 | +1.34 | +3.20 | +1.57 / +2.37 / +0.24 | -0.48 / +0.35 / +1.00 / +0.28 | -1.48 / +0.84 / +2.00 / +0.66 | 0.19 | 13.5% | 51.3% |
| ridge_all | penalty 1,000 (written) | 52.02% | +0.35 | +1.32 | +3.17 | +1.54 / +2.38 / +0.22 | -0.48 / +0.36 / +0.98 / +0.28 | -1.49 / +0.85 / +1.99 / +0.66 | 0.19 | 13.4% | 51.3% |
| ridge_all | penalty 10,000 | 51.99% | +0.32 | +1.24 | +2.96 | +1.30 / +2.49 / +0.10 | -0.47 / +0.37 / +0.89 / +0.26 | -1.48 / +0.90 / +1.91 / +0.64 | 0.19 | 12.7% | 51.3% |
| hier_600 | spread x0.5 | 52.05% | +0.39 | +1.21 | +2.90 | +1.78 / +0.77 / +1.43 | +0.11 / +0.19 / +1.20 / -0.07 | +0.42 / +0.38 / +1.52 / -0.13 | 0.21 | 17.3% | 51.1% |
| hier_600 | spread x1 (written) | 52.07% | +0.40 | +1.20 | +2.87 | +1.62 / +0.92 / +1.34 | -0.01 / +0.15 / +1.33 / -0.02 | -0.03 / +0.28 / +1.72 / -0.03 | 0.19 | 19.4% | 51.0% |
| hier_600 | spread x2 | 52.00% | +0.34 | +0.94 | +2.24 | +1.15 / +0.84 / +1.00 | -0.12 / +0.21 / +1.21 / -0.13 | -0.33 / +0.38 / +1.61 / -0.21 | 0.16 | 21.5% | 50.8% |
| hier_all | spread x0.5 | 52.05% | +0.38 | +1.60 | +3.82 | +1.65 / +2.01 / +1.25 | +0.02 / +0.32 / +0.87 / +0.18 | +0.07 / +0.91 / +1.58 / +0.48 | 0.20 | 12.5% | 51.5% |
| hier_all | spread x1 (written) | 52.06% | +0.39 | +1.55 | +3.71 | +1.68 / +2.25 / +0.93 | -0.09 / +0.35 / +1.04 / +0.10 | -0.30 / +0.92 / +1.78 / +0.23 | 0.20 | 14.9% | 51.3% |
| hier_all | spread x2 | 52.01% | +0.34 | +1.23 | +2.94 | +1.54 / +1.71 / +0.67 | -0.23 / +0.36 / +1.05 / -0.01 | -0.64 / +0.85 / +1.71 / -0.03 | 0.19 | 17.5% | 51.0% |
| lgbm_600 | 100 rounds | 51.76% | +0.09 | +0.21 | +0.49 | +0.88 / +0.15 / +0.04 | -0.35 / +0.21 / +0.44 / -0.09 | -0.56 / +0.35 / +0.60 / -0.13 | 0.14 | 19.6% | 50.2% |
| lgbm_600 | 200 rounds (written) | 51.68% | +0.01 | +0.01 | +0.02 | +0.87 / -0.24 / -0.13 | -0.44 / +0.13 / +0.48 / -0.27 | -0.65 / +0.20 / +0.60 / -0.37 | 0.14 | 22.7% | 50.0% |
| lgbm_600 | 400 rounds | 51.56% | -0.10 | -0.30 | -0.73 | +0.67 / -0.61 / -0.50 | -0.62 / +0.07 / +0.53 / -0.59 | -0.87 / +0.10 / +0.63 / -0.75 | 0.12 | 25.1% | 49.8% |
| lgbm_all | 100 rounds | 51.93% | +0.26 | +0.82 | +1.96 | +0.87 / +1.52 / +0.33 | -0.20 / +0.24 / +0.54 / +0.32 | -0.36 / +0.45 / +0.89 / +0.61 | 0.17 | 16.0% | 50.8% |
| lgbm_all | 200 rounds (written) | 51.86% | +0.19 | +0.46 | +1.11 | +0.44 / +1.08 / +0.06 | -0.43 / +0.43 / +0.53 / +0.04 | -0.68 / +0.72 / +0.77 / +0.06 | 0.17 | 19.6% | 50.5% |
| lgbm_all | 400 rounds | 51.73% | +0.06 | +0.10 | +0.25 | +0.52 / +0.44 / -0.30 | -0.61 / +0.27 / +0.44 / -0.08 | -0.83 / +0.42 / +0.59 / -0.11 | 0.14 | 22.2% | 50.1% |
| xgb_600 | 100 rounds | 51.73% | +0.07 | +0.16 | +0.38 | +0.82 / -0.07 / +0.12 | -0.12 / +0.23 / +0.39 / -0.31 | -0.20 / +0.39 / +0.52 / -0.45 | 0.13 | 19.5% | 50.2% |
| xgb_600 | 200 rounds (written) | 51.71% | +0.05 | +0.07 | +0.17 | +0.75 / -0.18 / +0.01 | -0.44 / +0.20 / +0.52 / -0.25 | -0.66 / +0.30 / +0.65 / -0.33 | 0.12 | 22.6% | 50.1% |
| xgb_600 | 400 rounds | 51.59% | -0.08 | -0.26 | -0.61 | +0.52 / -0.42 / -0.47 | -0.66 / +0.05 / +0.49 / -0.40 | -0.90 / +0.07 / +0.59 / -0.50 | 0.12 | 25.0% | 49.8% |
| xgb_all | 100 rounds | 51.96% | +0.29 | +0.90 | +2.16 | +0.78 / +1.93 / +0.24 | -0.24 / +0.36 / +0.60 / +0.29 | -0.45 / +0.71 / +1.00 / +0.54 | 0.16 | 15.8% | 50.9% |
| xgb_all | 200 rounds (written) | 51.83% | +0.16 | +0.37 | +0.89 | +0.47 / +1.14 / -0.22 | -0.50 / +0.31 / +0.45 / +0.18 | -0.78 / +0.52 / +0.64 / +0.29 | 0.17 | 19.5% | 50.4% |
| xgb_all | 400 rounds | 51.78% | +0.11 | +0.24 | +0.57 | +0.63 / +0.67 / -0.22 | -0.64 / +0.25 / +0.53 / +0.08 | -0.91 / +0.39 / +0.69 / +0.11 | 0.15 | 22.2% | 50.2% |

## Yardsticks on the same slots

| call | Sharpe | points | excess Sharpe | t | excess Sharpe by third |
| --- | --- | --- | --- | --- | --- |
| sign(RET_1) | 3.79 | +0.00 | +0.00 | +0.00 | +0.00 / +0.00 / +0.00 |
| always 1 | 1.22 | -1.13 | -1.65 | -3.96 | -3.72 / -0.15 / -1.35 |
| Ball at 1.2 (weighted, stops off, fallback on) | 4.24 | +0.13 | +0.46 | +1.10 | -1.41 / -0.36 / +1.60 |
| fallback switch alone | 4.06 | +0.14 | +0.53 | +1.26 | -0.54 / -0.75 / +1.28 |

The books' rows come from `results/books_daily.csv` (points here: the mean over dates). Its `sign(RET_1)` daily P&L matches this file's to 5.0e-07.

## The decay check (written settings; report only)

Points over `sign(RET_1)` by the model's age (slots since its decision), averaged over the models that reach the whole band. A fit's own calls are the first 21 slots of the first band.

| try | 0-125 | 126-251 | 252-377 | 378-503 | 504-629 | 630-755 | 756-881 | 882-1007 | 1008-1133 | 1134-1259 | 1260-1385 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ridge_600 | +0.30 | +0.24 | +0.26 | +0.19 | +0.20 | +0.14 | +0.15 | +0.16 | +0.15 | +0.23 | +0.16 |
| ridge_all | +0.26 | +0.26 | +0.27 | +0.19 | +0.21 | +0.17 | +0.16 | +0.19 | +0.18 | +0.28 | +0.14 |
| hier_600 | +0.32 | +0.25 | +0.25 | +0.22 | +0.20 | +0.15 | +0.17 | +0.18 | +0.13 | +0.18 | +0.10 |
| hier_all | +0.34 | +0.29 | +0.29 | +0.23 | +0.24 | +0.22 | +0.23 | +0.23 | +0.19 | +0.22 | +0.07 |
| lgbm_600 | -0.09 | +0.03 | +0.04 | +0.05 | +0.10 | +0.15 | +0.20 | +0.08 | +0.11 | +0.11 | -0.01 |
| lgbm_all | +0.08 | +0.10 | +0.13 | +0.13 | +0.18 | +0.22 | +0.22 | +0.09 | +0.11 | +0.15 | +0.03 |
| xgb_600 | -0.13 | +0.00 | +0.04 | +0.07 | +0.08 | +0.17 | +0.21 | +0.08 | +0.11 | +0.16 | +0.00 |
| xgb_all | +0.07 | +0.08 | +0.13 | +0.12 | +0.21 | +0.23 | +0.20 | +0.11 | +0.12 | +0.12 | +0.04 |
| models | 62 | 56 | 50 | 44 | 38 | 32 | 26 | 20 | 14 | 8 | 2 |

## What the fits learned (median over the decisions)

- ridge_600, standardized numbers at penalty 1,000: size +0.0123, days2_5 -0.0133, group_move +0.0010, s +0.0001, ft22 +0.0028, drift +0.0202.
- hier_600, group 1: numbers constant +0.5009, s +0.0067, size +0.0512, days2_5 +0.0014, group move +0.0164; spreads constant 0.0000, s 0.0216, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_600, group 2: numbers constant +0.4970, s +0.0104, size +0.1168, days2_5 -0.0304, group move -0.0016; spreads constant 0.0110, s 0.0362, size 0.0544, days2_5 0.0000; allocations with their own fit 70.
- hier_600, group 3: numbers constant +0.4924, s +0.0083, size +0.1115, days2_5 -0.0714, group move +0.0022; spreads constant 0.0000, s 0.0287, size 0.0000, days2_5 0.0143; allocations with their own fit 70.
- hier_600, group 4: numbers constant +0.4955, s +0.0113, size +0.1019, days2_5 -0.0013, group move -0.0073; spreads constant 0.0158, s 0.0294, size 0.0627, days2_5 0.0000; allocations with their own fit 66.
- lgbm_600, inputs by share of gain (mean over decisions): drift 6%, f27_o2 5%, f27_o3 5%, f08_k10 5%, f27_o1 5%, f26_k10 4%, f04z_k10 4%, f03a 4%, days2_5 4%, f07 4%.
- xgb_600, inputs by share of gain (mean over decisions): drift 6%, f27_o3 5%, f27_o2 5%, f27_o1 5%, f08_k10 5%, f04z_k10 4%, f26_k10 4%, f07 4%, days2_5 4%, f19 4%.
- ridge_all, standardized numbers at penalty 1,000: size +0.0175, days2_5 -0.0160, group_move +0.0004, s -0.0015, ft22 -0.0005, drift +0.0254.
- hier_all, group 1: numbers constant +0.5007, s +0.0073, size +0.0506, days2_5 +0.0029, group move +0.0167; spreads constant 0.0062, s 0.0211, size 0.0000, days2_5 0.0000; allocations with their own fit 70.
- hier_all, group 2: numbers constant +0.4973, s +0.0098, size +0.1237, days2_5 -0.0327, group move -0.0008; spreads constant 0.0100, s 0.0352, size 0.0533, days2_5 0.0000; allocations with their own fit 70.
- hier_all, group 3: numbers constant +0.4913, s +0.0088, size +0.1611, days2_5 -0.0810, group move -0.0041; spreads constant 0.0000, s 0.0368, size 0.0187, days2_5 0.0299; allocations with their own fit 70.
- hier_all, group 4: numbers constant +0.4973, s +0.0111, size +0.1021, days2_5 -0.0026, group move -0.0046; spreads constant 0.0112, s 0.0280, size 0.0767, days2_5 0.0293; allocations with their own fit 66.
- lgbm_all, inputs by share of gain (mean over decisions): drift 10%, days2_5 7%, f20 6%, size 5%, f27_o1 5%, f08_k10 4%, f27_o2 4%, f07 4%, f03a 4%, f27_o3 4%.
- xgb_all, inputs by share of gain (mean over decisions): drift 10%, days2_5 7%, f20 6%, size 5%, f27_o1 5%, f07 4%, f08_k10 4%, f27_o2 4%, f03a 4%, f27_o3 4%.

Run time: 36.0 min (fitting, summed over workers: ridge 0.2 min, hier 0.3 min, lgbm 36.8 min, xgb 104.6 min). Files: results/models_tries.csv (the try log), results/models_exam.csv (every try and setting, and the verdict), results/models_daily.csv (the graded dates' daily excess of every logged try; _1 is the written setting), results/models_decay.csv, results/models_fits.csv (what each fit learned).
