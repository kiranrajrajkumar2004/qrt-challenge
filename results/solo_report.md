# Step 2: solo test

- 570 tries: 57 voting columns x 2 directions x 5 group sets (all groups, then each group). 211,868 fold rows on 813 dates; dev only. 4.4 min.
- Pick per family: lookback on the floor (neighbouring lookbacks), then the direction with the higher floor. Passed = all 7 gates at the pick.
- DSR is against all 570 tries; PBO is per group set (114 tries).

## All groups (one direction for every group)

- 8 of 20 families pass all 7 gates. PBO 0.02. Yardsticks: always 1 Sharpe 1.09, sign(RET_1) momentum 2.58 (51.18%).

| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f12 | momentum | - | 2.58 | 2.58 | 51.18 | 1.54 | 0.04 | 0.0001 | 7/7 | 0.020 |
| f13pct | momentum | 5 | 2.22 | 2.30 | 51.04 | 1.31 | 0.26 | 0.0001 | 7/7 | 0.006 |
| f13z | momentum | 20 | 2.20 | 2.48 | 51.12 | 1.41 | 0.05 | 0.0001 | 7/7 | 0.013 |
| f15 | momentum | - | 2.18 | 2.18 | 50.84 | 0.71 | 0.01 | 0.0001 | 7/7 | 0.003 |
| f09 | momentum | 3 | 1.96 | 2.05 | 50.91 | 0.82 | 0.05 | 0.0001 | 7/7 | 0.001 |
| f13mm | momentum | 5 | 1.95 | 2.14 | 51.06 | 1.06 | 0.08 | 0.0001 | 6/7 | 0.002 |
| f10 | momentum | 3 | 1.94 | 2.02 | 51.00 | 0.99 | 0.09 | 0.0001 | 6/7 | 0.001 |
| f11 | momentum | 20 | 1.90 | 1.90 | 50.83 | 0.43 | 0.32 | 0.0001 | 7/7 | 0.001 |
| f16 | momentum | 20 | 1.62 | 1.84 | 50.67 | 0.23 | -0.03 | 0.0001 | 5/7 | 0.000 |
| f03b | momentum | 3 | 1.51 | 1.51 | 50.87 | 0.46 | 0.18 | 0.0091 | 6/7 | 0.000 |
| f01 | momentum | - | 1.46 | 1.46 | 50.77 | 0.33 | 0.08 | 0.0130 | 6/7 | 0.000 |
| f03a | momentum | - | 1.32 | 1.32 | 50.63 | 0.11 | 0.11 | 0.0156 | 5/7 | 0.000 |

## Group 1

- 0 of 20 families pass all 7 gates. PBO 0.01. Yardsticks: always 1 Sharpe -0.17, sign(RET_1) momentum 2.48 (52.41%).

| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f12 | momentum | - | 2.48 | 2.48 | 52.41 | 3.05 | -0.02 | 0.0001 | 6/7 | 0.015 |
| f13pct | momentum | 20 | 2.17 | 2.17 | 52.07 | 2.71 | 0.00 | 0.0001 | 6/7 | 0.003 |
| f13z | momentum | 20 | 2.06 | 2.31 | 52.24 | 2.94 | 0.03 | 0.0001 | 6/7 | 0.007 |
| f09 | momentum | 3 | 2.01 | 2.01 | 51.93 | 2.53 | 0.01 | 0.0001 | 6/7 | 0.001 |
| f01 | momentum | - | 1.87 | 1.87 | 52.04 | 2.50 | -0.01 | 0.0028 | 6/7 | 0.001 |
| f10 | momentum | 3 | 1.85 | 1.85 | 51.89 | 2.45 | 0.03 | 0.0001 | 6/7 | 0.001 |
| f13mm | momentum | 5 | 1.78 | 2.27 | 52.28 | 2.91 | 0.01 | 0.0001 | 6/7 | 0.006 |
| f15 | momentum | - | 1.73 | 1.73 | 51.35 | 1.96 | -0.04 | 0.0001 | 6/7 | 0.000 |
| f04mm | momentum | 5 | 1.62 | 2.06 | 52.25 | 2.73 | -0.01 | 0.0014 | 6/7 | 0.002 |
| f03a | momentum | - | 1.62 | 1.62 | 51.77 | 2.18 | -0.03 | 0.0055 | 6/7 | 0.000 |
| f11 | momentum | 3 | 1.55 | 1.55 | 51.43 | 2.01 | 0.05 | 0.0001 | 6/7 | 0.000 |
| f02 | momentum | 3 | 1.53 | 1.53 | 51.67 | 2.07 | -0.02 | 0.0069 | 6/7 | 0.000 |

## Group 2

- 0 of 20 families pass all 7 gates. PBO 0.17. Yardsticks: always 1 Sharpe 1.41, sign(RET_1) momentum 1.27 (51.03%).

| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f11 | momentum | 20 | 1.67 | 1.67 | 51.16 | -0.22 | 0.41 | 0.0001 | 5/7 | 0.000 |
| f16 | momentum | 20 | 1.53 | 1.53 | 51.06 | -0.34 | 0.04 | 0.0001 | 6/7 | 0.000 |
| f10 | momentum | 20 | 1.46 | 1.46 | 51.14 | -0.20 | 0.10 | 0.0001 | 6/7 | 0.000 |
| f09 | momentum | 3 | 1.44 | 1.53 | 51.18 | -0.14 | 0.08 | 0.0001 | 6/7 | 0.000 |
| f13mm | momentum | 20 | 1.37 | 1.60 | 51.25 | -0.04 | 0.06 | 0.0001 | 6/7 | 0.000 |
| f12 | momentum | - | 1.27 | 1.27 | 51.03 | -0.37 | 0.12 | 0.0001 | 5/7 | 0.000 |
| f15 | momentum | - | 1.19 | 1.19 | 50.85 | -0.65 | 0.04 | 0.0001 | 6/7 | 0.000 |
| f13pct | momentum | 5 | 0.97 | 1.24 | 50.98 | -0.52 | 0.32 | 0.0004 | 4/7 | 0.000 |
| f13z | momentum | 5 | 0.95 | 1.03 | 50.80 | -0.73 | 0.10 | 0.0019 | 4/7 | 0.000 |
| f07 | reversal | - | 0.90 | 0.90 | 50.82 | -0.61 | -0.04 | 0.0398 | 5/7 | 0.000 |
| f18 | momentum | 20 | 0.70 | 0.83 | 50.53 | -1.22 | 0.09 | 0.0041 | 6/7 | 0.000 |
| f04z | momentum | 5 | 0.67 | 0.76 | 50.69 | -0.84 | 0.11 | 0.1289 | 3/7 | 0.000 |

## Group 3

- 1 of 20 families pass all 7 gates. PBO 0.34. Yardsticks: always 1 Sharpe 1.28, sign(RET_1) momentum -0.59 (49.54%).

| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f07 | momentum | - | 1.48 | 1.48 | 51.24 | 0.25 | 0.11 | 0.0068 | 7/7 | 0.000 |
| f03b | momentum | 3 | 0.96 | 0.96 | 50.81 | -0.42 | 0.09 | 0.0721 | 3/7 | 0.000 |
| f04mm | momentum | 5 | 0.61 | 0.73 | 50.61 | -0.72 | 0.11 | 0.1483 | 3/7 | 0.000 |
| f12 | reversal | - | 0.59 | 0.59 | 50.46 | -0.96 | 0.04 | 0.0239 | 4/7 | 0.000 |
| f18 | momentum | 3 | 0.56 | 0.56 | 50.36 | -1.19 | -0.02 | 0.0554 | 3/7 | 0.000 |
| f15 | reversal | - | 0.48 | 0.48 | 50.34 | -1.22 | 0.05 | 0.0560 | 3/7 | 0.000 |
| f13pct | reversal | 5 | 0.43 | 0.61 | 50.48 | -1.04 | 0.24 | 0.0852 | 3/7 | 0.000 |
| f04z | momentum | 20 | 0.35 | 0.38 | 50.32 | -1.11 | -0.00 | 0.2571 | 3/7 | 0.000 |
| f11 | momentum | 20 | 0.34 | 0.72 | 50.46 | -1.24 | 0.31 | 0.1511 | 5/7 | 0.000 |
| f02 | momentum | 10 | 0.34 | 0.38 | 50.32 | -1.18 | 0.10 | 0.4095 | 4/7 | 0.000 |
| f08 | momentum | 1 | 0.31 | 0.32 | 50.27 | -1.29 | 0.14 | 0.3565 | 4/7 | 0.000 |
| f19 | reversal | - | 0.31 | 0.31 | 50.26 | -1.15 | -0.09 | 0.3252 | 4/7 | 0.000 |

## Group 4

- 7 of 20 families pass all 7 gates. PBO 0.09. Yardsticks: always 1 Sharpe 0.84, sign(RET_1) momentum 2.03 (51.79%).

| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f12 | momentum | - | 2.03 | 2.03 | 51.79 | 1.43 | 0.10 | 0.0001 | 7/7 | 0.002 |
| f15 | momentum | - | 1.98 | 1.98 | 51.57 | 1.17 | 0.10 | 0.0001 | 7/7 | 0.001 |
| f13z | momentum | 5 | 1.81 | 1.99 | 51.76 | 1.35 | 0.05 | 0.0001 | 7/7 | 0.001 |
| f13pct | momentum | 5 | 1.66 | 2.02 | 51.76 | 1.57 | 0.29 | 0.0001 | 7/7 | 0.002 |
| f08 | momentum | 20 | 1.39 | 1.39 | 51.29 | 0.71 | 0.13 | 0.0139 | 6/7 | 0.000 |
| f11 | momentum | 3 | 1.20 | 1.51 | 51.26 | 0.71 | 0.14 | 0.0001 | 6/7 | 0.000 |
| f10 | momentum | 20 | 1.04 | 1.57 | 51.28 | 0.73 | 0.11 | 0.0001 | 6/7 | 0.000 |
| f13mm | momentum | 5 | 0.91 | 1.43 | 51.26 | 0.68 | 0.11 | 0.0001 | 7/7 | 0.000 |
| f02 | momentum | 20 | 0.81 | 1.34 | 51.24 | 0.66 | 0.18 | 0.0181 | 7/7 | 0.000 |
| f16 | momentum | 20 | 0.77 | 1.16 | 50.86 | 0.11 | 0.07 | 0.0001 | 6/7 | 0.000 |
| f03a | momentum | - | 0.58 | 0.58 | 50.54 | -0.34 | 0.12 | 0.1797 | 4/7 | 0.000 |
| f09 | momentum | 20 | 0.57 | 1.17 | 50.93 | 0.21 | 0.04 | 0.0001 | 7/7 | 0.000 |

Files: results/solo_summary.csv, solo_picks.csv, solo_folds.csv, solo_buckets.csv, solo_daily.csv
