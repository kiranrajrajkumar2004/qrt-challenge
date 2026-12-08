# 8 Dec findings: tables

Made by `python findings.py`. Diagnostics only (no new book candidates); four dev folds, sealed block closed. The written summary is results/findings_8dec.md. Accuracy in %; t is a daily series against 0; "t vs X" is the daily P&L minus X's on the same dates.
Run time 15 s.

## 1. Book versions against sign(RET_1) (all groups)

| version | accuracy % | Sharpe | t | t vs always 1 | t vs sign(RET_1) | vs sign, fold 0 | vs sign, fold 1 | vs sign, fold 2 | vs sign, fold 3 | gates | Sharpe folds 0-1 / 2-3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| draft book (5) | 51.74 | 4.00 | 7.18 | 2.88 | 2.59 | 0.11 | 2.19 | 0.72 | 1.93 | 7/7 | 3.00 / 5.03 |
| without the turnover pair (4) | 51.68 | 3.62 | 6.51 | 2.72 | 2.67 | 0.56 | 1.66 | 1.10 | 1.85 | 7/7 | 2.65 / 4.64 |
| without both sweep pairs (3) | 51.61 | 3.36 | 6.04 | 2.47 | 2.46 | 0.35 | 1.30 | 1.19 | 1.97 | 7/7 | 2.30 / 4.50 |
| streak + other groups in group 3 (2) | 51.57 | 3.31 | 5.95 | 2.43 | 2.44 | -0.24 | 1.84 | 1.13 | 1.99 | 7/7 | 2.25 / 4.43 |
| sign(RET_1) alone (1) | 51.18 | 2.58 | 4.64 | 1.54 | - | - | - | - | - | 7/7 | 1.85 / 3.33 |
| always 1 | 50.74 | 1.09 | 1.95 | - | -1.54 | - | - | - | - | - | - |

## 2. Per group

Accuracy by fold:

| group | calls | fold 0 | fold 1 | fold 2 | fold 3 | all |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | book | 51.45 | 51.11 | 53.05 | 54.60 | 52.56 |
| 1 | sign(RET_1) | 51.28 | 51.01 | 53.41 | 53.95 | 52.41 |
| 1 | always 1 | 49.63 | 51.72 | 47.64 | 50.25 | 49.81 |
| 2 | book | 51.44 | 50.16 | 51.16 | 51.59 | 51.09 |
| 2 | sign(RET_1) | 51.90 | 49.78 | 51.24 | 51.20 | 51.03 |
| 2 | always 1 | 51.82 | 51.18 | 51.01 | 51.07 | 51.27 |
| 3 | book | 50.86 | 52.02 | 51.35 | 50.80 | 51.26 |
| 3 | sign(RET_1) | 50.73 | 49.61 | 49.84 | 47.96 | 49.54 |
| 3 | always 1 | 51.85 | 50.81 | 51.38 | 50.24 | 51.07 |
| 4 | book | 51.62 | 52.05 | 52.93 | 51.83 | 52.10 |
| 4 | sign(RET_1) | 51.03 | 51.76 | 52.75 | 51.64 | 51.79 |
| 4 | always 1 | 50.59 | 52.41 | 50.90 | 49.26 | 50.79 |

The draft book against always 1 and sign(RET_1) in each group. "Points of the overall lead" splits the book's lead over sign(RET_1) (all fold rows) by group:

| group | book - always 1 (points) | t vs always 1 | folds ahead of always 1 | book - sign(RET_1) (points) | t vs sign(RET_1) | folds ahead of sign(RET_1) | points of the overall lead |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.74 | 3.30 | 3 | 0.14 | 0.34 | 3 | 0.04 |
| 2 | -0.18 | -0.32 | 2 | 0.06 | 0.24 | 2 | 0.02 |
| 3 | 0.18 | 0.30 | 2 | 1.72 | 3.00 | 4 | 0.44 |
| 4 | 1.32 | 1.85 | 3 | 0.31 | 1.49 | 4 | 0.07 |

Group 3, by fold:

| calls (group 3 rows) | fold 0 | fold 1 | fold 2 | fold 3 | all |
| --- | --- | --- | --- | --- | --- |
| sign(RET_1) | 50.73 | 49.61 | 49.84 | 47.96 | 49.54 |
| always 1 | 51.85 | 50.81 | 51.38 | 50.24 | 51.07 |
| other groups today (f07) | 50.77 | 51.75 | 51.63 | 50.79 | 51.24 |

## 3. The draft book: who votes and who wins

"Members split": rows where at least one member says up and another says down. "Wins splits": on those rows, the share where the book's call goes the member's way.

| per group | group 1 | group 2 | group 3 | group 4 |
| --- | --- | --- | --- | --- |
| members voting, mean | 1.71 | 1.41 | 2.41 | 2.41 |
| streak is the only voter % | 41.25 | 58.54 | 0.08 | 0.00 |
| members split % | 26.78 | 15.61 | 56.13 | 30.02 |
| f04mm_k5|f06_k3|top|1: votes % | 29.04 | 0.00 | 0.00 | 0.00 |
| f04mm_k5|f06_k3|top|1: wins splits % | 88.69 | - | - | - |
| f11_k20|f20|top|all: votes % | 41.91 | 41.46 | 40.91 | 41.02 |
| f11_k20|f20|top|all: wins splits % | 67.53 | 87.61 | 47.27 | 28.32 |
| f12|all: votes % | 100.00 | 100.00 | 100.00 | 100.00 |
| f12|all: wins splits % | 21.37 | 12.39 | 24.94 | 69.10 |
| f13z_k5|4: votes % | 0.00 | 0.00 | 0.00 | 100.00 |
| f13z_k5|4: wins splits % | - | - | - | 74.43 |
| f07|3: votes % | 0.00 | 0.00 | 99.87 | 0.00 |
| f07|3: wins splits % | - | - | 85.29 | - |

Vote sizes (fold rows where the member reads):

| member | reads on % of fold rows | median |vote| | 90th percentile |vote| |
| --- | --- | --- | --- |
| f04mm_k5|f06_k3|top|1 | 7.368 | 0.384 | 0.500 |
| f11_k20|f20|top|all | 49.626 | 0.100 | 0.200 |
| f12|all | 100.000 | 0.050 | 0.100 |
| f13z_k5|4 | 23.613 | 0.263 | 0.425 |
| f07|3 | 25.573 | 0.243 | 0.441 |

## 4. The step 3 sweep and its two joiners

| group set | tries | beat the feature alone | beat the best fake | all 7 gates | join |
| --- | --- | --- | --- | --- | --- |
| 1 | 360 | 123 | 1 | 46 | 1 |
| 2 | 360 | 145 | 0 | 24 | 0 |
| 3 | 360 | 170 | 0 | 8 | 0 |
| 4 | 360 | 149 | 0 | 67 | 0 |
| all | 360 | 95 | 1 | 70 | 1 |

| pair | group | Sharpe | feature alone | fake p | best fake, 95th pct | share of rows voted on | accuracy | always 1 on those rows | share of 1 calls | t vs always 1 | Sharpe folds 0-1 | Sharpe folds 2-3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f11_k20|f20|top | all | 3.741 | 1.903 | 0.001 | 3.139 | 0.496 | 0.516 | 0.513 | 0.624 | 1.123 | 3.268 | 4.243 |
| f04mm_k5|f06_k3|top | 1 | 5.223 | 2.063 | 0.011 | 4.680 | 0.290 | 0.558 | 0.479 | 0.408 | 4.354 | 4.309 | 5.903 |

## 5. If-statements on sign(RET_1)

sign(RET_1) on the rows where each condition is in its top half against its bottom half (the step 3 sweep's tries; its fake p compares the half's Sharpe with the best of 360 fake conditions):

| group set | condition | top half, % of rows | accuracy, top % | accuracy, bottom % | gap (points) | Welch t of the gap | folds with top > bottom | sweep fake p, top | sweep fake p, bottom |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | f05 | 44.25 | 51.36 | 51.03 | 0.33 | 0.60 | 3 | 1.00 | 1.00 |
| all | f06_k3 | 34.13 | 51.54 | 50.99 | 0.55 | 0.62 | 3 | 1.00 | 1.00 |
| all | f06_k5 | 38.09 | 51.11 | 51.22 | -0.11 | -0.03 | 2 | 1.00 | 1.00 |
| all | f06_k10 | 44.92 | 51.09 | 51.25 | -0.15 | 0.00 | 2 | 1.00 | 1.00 |
| all | f14_k3 | 36.10 | 51.84 | 50.80 | 1.04 | 2.20 | 4 | 0.92 | 1.00 |
| all | f14_k5 | 40.94 | 51.79 | 50.75 | 1.04 | 2.48 | 4 | 0.75 | 1.00 |
| all | f14_k10 | 47.75 | 51.32 | 51.05 | 0.27 | 0.56 | 3 | 1.00 | 1.00 |
| all | f17 | 50.00 | 51.15 | 51.21 | -0.06 | -0.11 | 2 | 1.00 | 0.81 |
| all | f20 | 49.63 | 51.43 | 50.96 | 0.47 | 1.21 | 2 | 0.26 | 1.00 |
| 1 | f05 | 36.46 | 52.89 | 52.14 | 0.75 | 0.61 | 1 | 1.00 | 1.00 |
| 1 | f06_k3 | 29.04 | 54.80 | 51.43 | 3.37 | 2.60 | 4 | 0.05 | 1.00 |
| 1 | f06_k5 | 32.03 | 52.91 | 52.18 | 0.73 | 0.58 | 3 | 1.00 | 1.00 |
| 1 | f06_k10 | 38.54 | 53.15 | 51.95 | 1.20 | 1.02 | 3 | 0.97 | 1.00 |
| 1 | f14_k3 | 33.23 | 53.28 | 51.98 | 1.30 | 0.66 | 3 | 1.00 | 1.00 |
| 1 | f14_k5 | 37.84 | 52.79 | 52.18 | 0.60 | 0.04 | 3 | 1.00 | 1.00 |
| 1 | f14_k10 | 44.26 | 52.78 | 52.12 | 0.66 | 0.41 | 3 | 1.00 | 1.00 |
| 1 | f17 | 50.00 | 53.27 | 51.56 | 1.72 | 1.81 | 4 | 1.00 | 1.00 |
| 1 | f20 | 49.99 | 52.55 | 52.29 | 0.26 | 0.31 | 3 | 1.00 | 1.00 |
| 2 | f05 | 46.81 | 51.41 | 50.69 | 0.72 | 0.77 | 2 | 1.00 | 1.00 |
| 2 | f06_k3 | 33.16 | 51.92 | 50.59 | 1.33 | 1.25 | 4 | 1.00 | 1.00 |
| 2 | f06_k5 | 37.45 | 50.97 | 51.07 | -0.10 | -0.10 | 1 | 1.00 | 1.00 |
| 2 | f06_k10 | 44.21 | 50.84 | 51.18 | -0.33 | -0.35 | 2 | 1.00 | 1.00 |
| 2 | f14_k3 | 37.01 | 51.27 | 50.89 | 0.39 | 0.73 | 2 | 1.00 | 1.00 |
| 2 | f14_k5 | 41.55 | 51.64 | 50.60 | 1.04 | 1.33 | 4 | 1.00 | 1.00 |
| 2 | f14_k10 | 48.41 | 51.15 | 50.92 | 0.23 | 0.07 | 3 | 1.00 | 1.00 |
| 2 | f17 | 50.00 | 50.88 | 51.18 | -0.30 | -0.36 | 2 | 1.00 | 1.00 |
| 2 | f20 | 49.78 | 51.52 | 50.47 | 1.05 | 1.40 | 3 | 1.00 | 1.00 |
| 3 | f05 | 46.06 | 49.51 | 49.56 | -0.05 | -0.06 | 2 | 1.00 | 1.00 |
| 3 | f06_k3 | 39.74 | 49.51 | 49.56 | -0.05 | -0.05 | 2 | 1.00 | 1.00 |
| 3 | f06_k5 | 45.68 | 49.57 | 49.51 | 0.06 | 0.07 | 1 | 1.00 | 1.00 |
| 3 | f06_k10 | 52.00 | 49.03 | 50.09 | -1.06 | -1.20 | 1 | 1.00 | 1.00 |
| 3 | f14_k3 | 38.24 | 50.05 | 49.23 | 0.82 | 0.95 | 4 | 1.00 | 1.00 |
| 3 | f14_k5 | 43.20 | 50.20 | 49.04 | 1.16 | 0.87 | 3 | 1.00 | 1.00 |
| 3 | f14_k10 | 49.67 | 49.32 | 49.76 | -0.44 | -0.69 | 2 | 1.00 | 1.00 |
| 3 | f17 | 50.00 | 49.26 | 49.82 | -0.56 | -0.73 | 1 | 1.00 | 1.00 |
| 3 | f20 | 49.44 | 49.30 | 49.88 | -0.58 | -0.79 | 1 | 1.00 | 1.00 |
| 4 | f05 | 47.89 | 52.00 | 51.60 | 0.39 | 0.38 | 3 | 1.00 | 1.00 |
| 4 | f06_k3 | 34.56 | 50.75 | 52.34 | -1.59 | -1.45 | 1 | 1.00 | 0.99 |
| 4 | f06_k5 | 37.07 | 51.64 | 51.88 | -0.23 | -0.22 | 3 | 1.00 | 1.00 |
| 4 | f06_k10 | 44.85 | 52.05 | 51.58 | 0.47 | 0.45 | 3 | 1.00 | 1.00 |
| 4 | f14_k3 | 35.89 | 53.12 | 51.05 | 2.08 | 2.17 | 4 | 1.00 | 1.00 |
| 4 | f14_k5 | 41.18 | 52.79 | 51.09 | 1.70 | 2.39 | 4 | 0.98 | 1.00 |
| 4 | f14_k10 | 48.72 | 52.30 | 51.31 | 0.98 | 0.84 | 2 | 1.00 | 1.00 |
| 4 | f17 | 50.00 | 51.20 | 52.38 | -1.18 | -1.27 | 1 | 1.00 | 0.99 |
| 4 | f20 | 49.27 | 52.42 | 51.23 | 1.20 | 1.51 | 3 | 1.00 | 1.00 |

As a policy: momentum where the condition is in its top half, always 1 on the rest of that group set:

| condition | group set | top half, % of rows | momentum on the top half % | momentum on the rest % | always 1 on the rest % | momentum everywhere % | momentum on top, 1 elsewhere % | t against momentum everywhere |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f14_k3 | all | 36.10 | 51.84 | 50.80 | 50.92 | 51.18 | 51.26 | -0.00 |
| f14_k5 | all | 40.94 | 51.79 | 50.75 | 50.63 | 51.18 | 51.11 | -0.48 |
| f14_k3 | 4 | 35.89 | 53.12 | 51.05 | 50.62 | 51.79 | 51.52 | -0.52 |
| f14_k5 | 4 | 41.18 | 52.79 | 51.09 | 50.57 | 51.79 | 51.48 | -0.68 |
| f06_k3 | 1 | 29.04 | 54.80 | 51.43 | 50.59 | 52.41 | 51.81 | -0.93 |
| f06_k3 | 2 | 33.16 | 51.92 | 50.59 | 51.53 | 51.03 | 51.66 | 0.97 |
| f20 | all | 49.63 | 51.43 | 50.93 | 50.16 | 51.18 | 50.79 | -1.96 |
| f17 | 1 | 50.00 | 53.27 | 51.56 | 50.59 | 52.41 | 51.93 | -1.44 |

## 6. Group features

Step 2 picks for the features that read the group or the market (streak f12 for reference):

| group set | feature | direction | accuracy % | floor Sharpe | t | t vs always 1 | Sharpe folds 0-1 | Sharpe folds 2-3 | gates passed | failed gates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | f12 | momentum | 51.18 | 2.58 | 4.64 | 1.54 | 1.85 | 3.33 | 7 | - |
| all | f01 | momentum | 50.77 | 1.46 | 2.62 | 0.33 | 0.44 | 2.51 | 6 | halves |
| all | f03a | momentum | 50.63 | 1.32 | 2.36 | 0.11 | 0.42 | 2.23 | 5 | halves, zero_calls_right |
| all | f02_k3 | momentum | 50.77 | 1.31 | 2.36 | 0.19 | 0.98 | 1.64 | 6 | direction |
| all | f03b_k3 | momentum | 50.87 | 1.51 | 2.71 | 0.46 | 0.91 | 2.12 | 6 | halves |
| all | f04pct_k5 | momentum | 50.68 | 1.17 | 2.22 | 0.06 | 0.69 | 1.79 | 5 | halves, zero_calls_right |
| all | f04z_k20 | momentum | 50.92 | 1.28 | 3.26 | 0.77 | 0.87 | 2.75 | 6 | halves |
| all | f04mm_k5 | momentum | 50.76 | 1.08 | 2.66 | 0.38 | 1.20 | 1.76 | 7 | - |
| all | f07 | reversal | 50.18 | 0.25 | 0.44 | -1.06 | -0.55 | 1.10 | 3 | halves, direction, zero_calls_right, null |
| all | f08_k10 | momentum | 50.83 | 0.67 | 2.49 | 0.41 | 1.17 | 1.63 | 7 | - |
| 1 | f12 | momentum | 52.41 | 2.48 | 4.32 | 3.05 | 1.27 | 3.55 | 6 | halves |
| 1 | f01 | momentum | 52.04 | 1.87 | 3.26 | 2.50 | 0.61 | 2.89 | 6 | halves |
| 1 | f03a | momentum | 51.77 | 1.62 | 2.82 | 2.18 | 0.63 | 2.41 | 6 | halves |
| 1 | f02_k3 | momentum | 51.67 | 1.53 | 2.66 | 2.07 | 0.71 | 2.18 | 6 | halves |
| 1 | f03b_k3 | momentum | 51.64 | 1.50 | 2.62 | 2.10 | 0.27 | 2.48 | 5 | halves, direction |
| 1 | f04pct_k20 | momentum | 51.87 | 1.51 | 2.99 | 2.32 | 0.22 | 2.91 | 6 | halves |
| 1 | f04z_k20 | momentum | 52.22 | 1.41 | 3.55 | 2.82 | 0.96 | 2.90 | 6 | halves |
| 1 | f04mm_k5 | momentum | 52.25 | 1.62 | 3.60 | 2.73 | 1.12 | 2.83 | 6 | halves |
| 1 | f07 | reversal | 51.07 | 0.97 | 1.70 | 1.37 | 0.39 | 1.44 | 5 | halves, null |
| 1 | f08_k1 | momentum | 51.00 | 0.91 | 1.59 | 1.38 | -0.15 | 1.74 | 4 | halves, direction, null |
| 2 | f12 | momentum | 51.03 | 1.27 | 2.23 | -0.37 | 1.02 | 1.53 | 5 | direction, zero_calls_right |
| 2 | f01 | momentum | 50.53 | 0.58 | 1.02 | -1.16 | -0.01 | 1.19 | 3 | halves, direction, zero_calls_right, null |
| 2 | f03a | momentum | 50.12 | 0.13 | 0.22 | -1.79 | -0.72 | 1.00 | 1 | halves, direction, zero_calls_right, ones_beat_base, zeros_beat_base, null |
| 2 | f02_k3 | momentum | 50.28 | -0.01 | 0.55 | -1.53 | -0.27 | 0.92 | 3 | halves, direction, zero_calls_right, null |
| 2 | f03b_k3 | momentum | 50.12 | 0.14 | 0.24 | -1.79 | -0.52 | 0.81 | 1 | halves, direction, zero_calls_right, ones_beat_base, zeros_beat_base, null |
| 2 | f04pct_k5 | momentum | 50.88 | 0.63 | 1.69 | -0.63 | -0.05 | 2.02 | 3 | halves, direction, zero_calls_right, null |
| 2 | f04z_k5 | momentum | 50.69 | 0.67 | 1.33 | -0.84 | -0.30 | 1.86 | 3 | halves, direction, zero_calls_right, null |
| 2 | f04mm_k5 | reversal | 50.32 | 0.17 | 0.62 | -1.19 | 0.57 | 0.14 | 3 | halves, direction, zero_calls_right, null |
| 2 | f07 | reversal | 50.82 | 0.90 | 1.57 | -0.61 | 0.48 | 1.33 | 5 | halves, zero_calls_right |
| 2 | f08_k20 | momentum | 50.63 | 0.64 | 1.22 | -0.87 | 1.29 | 0.10 | 3 | halves, direction, zero_calls_right, null |
| 3 | f12 | reversal | 50.46 | 0.59 | 1.04 | -0.96 | -0.23 | 1.35 | 4 | halves, direction, zero_calls_right |
| 3 | f01 | momentum | 50.19 | 0.22 | 0.39 | -1.36 | 0.76 | -0.26 | 3 | halves, direction, zero_calls_right, null |
| 3 | f03a | momentum | 50.09 | 0.10 | 0.18 | -1.55 | 0.53 | -0.27 | 1 | halves, direction, zero_calls_right, ones_beat_base, zeros_beat_base, null |
| 3 | f02_k10 | momentum | 50.32 | 0.34 | 0.66 | -1.18 | 0.37 | 0.38 | 4 | direction, zero_calls_right, null |
| 3 | f03b_k3 | momentum | 50.81 | 0.96 | 1.68 | -0.42 | 2.26 | -0.17 | 3 | halves, direction, zero_calls_right, null |
| 3 | f04pct_k20 | momentum | 50.45 | 0.07 | 0.94 | -0.91 | 0.69 | 0.41 | 5 | zero_calls_right, null |
| 3 | f04z_k20 | momentum | 50.32 | 0.35 | 0.67 | -1.11 | 1.13 | -0.27 | 3 | halves, direction, zero_calls_right, null |
| 3 | f04mm_k5 | momentum | 50.61 | 0.61 | 1.28 | -0.72 | 1.74 | -0.16 | 3 | halves, direction, zero_calls_right, null |
| 3 | f07 | momentum | 51.24 | 1.48 | 2.59 | 0.25 | 1.61 | 1.37 | 7 | - |
| 3 | f08_k1 | momentum | 50.27 | 0.31 | 0.56 | -1.29 | 0.45 | 0.20 | 4 | halves, zero_calls_right, null |
| 4 | f12 | momentum | 51.79 | 2.03 | 3.53 | 1.43 | 1.49 | 2.65 | 7 | - |
| 4 | f01 | momentum | 50.30 | 0.32 | 0.55 | -0.67 | 0.14 | 0.57 | 3 | halves, direction, zero_calls_right, null |
| 4 | f03a | momentum | 50.54 | 0.58 | 1.01 | -0.34 | 0.60 | 0.57 | 4 | direction, zero_calls_right, null |
| 4 | f02_k20 | momentum | 51.24 | 0.81 | 2.32 | 0.66 | 1.02 | 1.83 | 7 | - |
| 4 | f03b_k20 | momentum | 50.48 | 0.51 | 0.89 | -0.47 | 0.12 | 1.09 | 3 | halves, direction, zero_calls_right, null |
| 4 | f04pct_k5 | momentum | 50.61 | 0.10 | 1.14 | -0.27 | 1.26 | -0.17 | 3 | halves, direction, zero_calls_right, null |
| 4 | f04z_k5 | momentum | 50.42 | 0.13 | 0.77 | -0.50 | 0.61 | 0.23 | 3 | halves, direction, zero_calls_right, null |
| 4 | f04mm_k5 | momentum | 50.49 | 0.30 | 0.91 | -0.42 | 0.53 | 0.53 | 4 | direction, zero_calls_right, null |
| 4 | f07 | reversal | 50.15 | 0.16 | 0.28 | -0.80 | -0.19 | 0.66 | 3 | halves, direction, zero_calls_right, null |
| 4 | f08_k20 | momentum | 51.29 | 1.39 | 2.41 | 0.71 | 0.77 | 2.32 | 6 | halves |

Does today's group move say where most of the group goes tomorrow? Group mean of RET_1 above 0 against the majority of the group's targets the next day (group-days with at least 5 rows; even splits left out):

| per group (fold rows) | group 1 | group 2 | group 3 | group 4 |
| --- | --- | --- | --- | --- |
| group-days | 746.0 | 746.0 | 745.0 | 731.0 |
| group up today -> most of it up tomorrow % | 55.5 | 50.1 | 50.2 | 51.0 |
|   fold 0 % | 50.8 | 46.5 | 50.0 | 48.7 |
|   fold 1 % | 47.3 | 50.3 | 48.9 | 50.0 |
|   fold 2 % | 60.3 | 53.5 | 51.9 | 57.9 |
|   fold 3 % | 63.3 | 50.3 | 50.0 | 47.5 |
| same with breadth (most rows up today) % | 55.2 | 49.3 | 51.7 | 50.9 |
| rows that go with most of their group % | 64.5 | 62.0 | 60.9 | 62.3 |
| row accuracy of the group call % | 52.0 | 50.5 | 50.2 | 50.3 |
| own call agrees with the group call % | 63.2 | 61.7 | 60.1 | 61.2 |

## 7. The test set

Only the TS, ALLOCATION and GROUP columns (training, sealed block included, and test):

| part | dates | allocations | group 1: allocations (rows %) | group 2: allocations (rows %) | group 3: allocations (rows %) | group 4: allocations (rows %) | dates with all 4 groups |
| --- | --- | --- | --- | --- | --- | --- | --- |
| train, all | 2522 | 278 | 70 (19%) | 70 (26%) | 70 (32%) | 68 (23%) | 1273 |
| dev before the folds | 1233 | 278 | 70 (8%) | 70 (26%) | 70 (43%) | 68 (23%) | 192 |
| dev folds | 813 | 276 | 70 (25%) | 70 (25%) | 70 (26%) | 66 (24%) | 684 |
| embargo | 20 | 276 | 70 (22%) | 70 (26%) | 70 (26%) | 66 (25%) | 17 |
| sealed | 456 | 276 | 70 (25%) | 70 (25%) | 70 (25%) | 66 (24%) | 380 |
| test | 120 | 278 | 70 (25%) | 70 (25%) | 70 (25%) | 68 (25%) | 102 |

- Training allocations ever in two groups: 0.
- Test allocations: 278; also in training: 278; new: 0; in a different group than in training: 0.
- Test allocations seen in the dev folds: 276; in the sealed block: 276.
- Sealed-block allocations seen in the dev folds: 276 of 276.
- Test allocations missing from the folds and everything after them: ALLOCATION_14 (group 4): 19 training dates (time 686-704), 102 test dates; ALLOCATION_46 (group 4): 19 training dates (time 686-704), 102 test dates.
