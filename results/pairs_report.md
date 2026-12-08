# Step 3: pairs

- Written pairs P1-P5 in 5 group sets (25 tries), then the sweep: 1800 tries (20 voting families x 9 conditioner columns x 2 halves x 5 group sets). 2.1 min.
- Joins = beats the feature alone (P2: the plain sum of its parts) on Sharpe, beats the best fake over the same number of tries (p < 0.05), and passes all 7 gates.

## Written pairs

| pair | group | feature | Sharpe | compared with | its Sharpe | fake p | gates | DSR | joins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | all | f15 reversal (top f17) | -2.14 | alone: f15 momentum | 2.18 | 1.000 | 1/7 | 0.000 | no |
| P2 | all | f09_k3 momentum (flip f18_k3) | -0.37 | plain sum: f09_k3 momentum + f18_k3 momentum | 2.01 | 1.000 | 1/7 | 0.000 | no |
| P3 | all | f09_k3 momentum (bottom f20) | 1.25 | alone: f09_k3 momentum | 2.05 | 1.000 | 5/7 | 0.098 | no |
| P4 | all | f02_k3 momentum (bottom f06_k3) | 0.57 | alone: f02_k3 momentum | 1.31 | 1.000 | 4/7 | 0.007 | no |
| P5 | all | f01 momentum (bottom f05) | 0.73 | alone: f01 momentum | 1.46 | 1.000 | 5/7 | 0.016 | no |
| P1 | 1 | f15 reversal (top f17) | -2.49 | alone: f15 momentum | 1.73 | 1.000 | 1/7 | 0.000 | no |
| P2 | 1 | f09_k3 momentum (flip f18_k3) | -0.43 | plain sum: f09_k3 momentum + f18_k3 momentum | 1.69 | 1.000 | 1/7 | 0.000 | no |
| P3 | 1 | f09_k3 momentum (bottom f20) | 1.64 | alone: f09_k3 momentum | 2.01 | 0.991 | 6/7 | 0.281 | no |
| P4 | 1 | f02_k3 momentum (bottom f06_k3) | 0.47 | alone: f02_k3 momentum | 1.53 | 1.000 | 3/7 | 0.013 | no |
| P5 | 1 | f01 momentum (bottom f05) | 1.45 | alone: f01 momentum | 1.87 | 0.997 | 5/7 | 0.238 | no |
| P1 | 2 | f15 reversal (top f17) | -0.96 | alone: f15 momentum | 1.19 | 1.000 | 1/7 | 0.000 | no |
| P2 | 2 | f09_k3 momentum (flip f18_k3) | 0.24 | plain sum: f09_k3 momentum + f18_k3 momentum | 1.78 | 1.000 | 3/7 | 0.001 | no |
| P3 | 2 | f09_k3 momentum (bottom f20) | 0.45 | alone: f09_k3 momentum | 1.53 | 1.000 | 4/7 | 0.004 | no |
| P4 | 2 | f02_k3 momentum (bottom f06_k3) | 0.26 | alone: f02_k3 momentum | 0.31 | 1.000 | 1/7 | 0.007 | no |
| P5 | 2 | f01 momentum (bottom f05) | 0.20 | alone: f01 momentum | 0.58 | 1.000 | 3/7 | 0.012 | no |
| P1 | 3 | f15 reversal (top f17) | 0.57 | alone: f15 reversal | 0.48 | 0.916 | 3/7 | 0.007 | no |
| P2 | 3 | f09_k3 momentum (flip f18_k3) | -0.49 | plain sum: f09_k3 reversal + f18_k3 momentum | 1.04 | 1.000 | 1/7 | 0.000 | no |
| P3 | 3 | f09_k3 momentum (bottom f20) | -0.38 | alone: f09_k3 reversal | 0.47 | 1.000 | 1/7 | 0.000 | no |
| P4 | 3 | f02_k10 momentum (bottom f06_k10) | 0.66 | alone: f02_k10 momentum | 0.38 | 0.853 | 3/7 | 0.056 | no |
| P5 | 3 | f01 momentum (bottom f05) | 0.13 | alone: f01 momentum | 0.22 | 1.000 | 3/7 | 0.009 | no |
| P1 | 4 | f15 reversal (top f17) | -1.28 | alone: f15 momentum | 1.98 | 1.000 | 1/7 | 0.000 | no |
| P2 | 4 | f09_k20 momentum (flip f18_k20) | 0.00 | plain sum: f09_k20 momentum + f18_k20 reversal | 1.22 | 1.000 | 1/7 | 0.000 | no |
| P3 | 4 | f09_k20 momentum (bottom f20) | 0.39 | alone: f09_k20 momentum | 1.17 | 1.000 | 7/7 | 0.003 | no |
| P4 | 4 | f02_k20 momentum (bottom f06_k10) | 0.80 | alone: f02_k20 momentum | 1.34 | 0.981 | 4/7 | 0.066 | no |
| P5 | 4 | f01 momentum (bottom f05) | 0.13 | alone: f01 momentum | 0.32 | 1.000 | 3/7 | 0.011 | no |

## Sweep

- Group set all: 95 of 360 beat the feature alone, 1 beat the best fake, 1 join. Best fake Sharpe (95th percentile of the best over 360 tries): 3.14. PBO 0.04.
- Group set 1: 123 of 360 beat the feature alone, 1 beat the best fake, 1 join. Best fake Sharpe (95th percentile of the best over 360 tries): 4.68. PBO 0.42.
- Group set 2: 145 of 360 beat the feature alone, 0 beat the best fake, 0 join. Best fake Sharpe (95th percentile of the best over 360 tries): 3.87. PBO 0.24.
- Group set 3: 170 of 360 beat the feature alone, 0 beat the best fake, 0 join. Best fake Sharpe (95th percentile of the best over 360 tries): 3.23. PBO 0.49.
- Group set 4: 149 of 360 beat the feature alone, 0 beat the best fake, 0 join. Best fake Sharpe (95th percentile of the best over 360 tries): 4.03. PBO 0.09.

Top 15 sweep tries by Sharpe:

| try | group | Sharpe | alone | fake p | gates | joins |
| --- | --- | --- | --- | --- | --- | --- |
| f04mm_k5|f06_k3|top momentum | 1 | 5.22 | 2.06 | 0.011 | 7/7 | yes |
| f12|f06_k3|top momentum | 1 | 4.50 | 2.48 | 0.053 | 6/7 | no |
| f13pct_k20|f06_k3|top momentum | 1 | 4.20 | 2.17 | 0.102 | 6/7 | no |
| f13z_k20|f06_k3|top momentum | 1 | 4.18 | 2.31 | 0.102 | 6/7 | no |
| f13mm_k5|f06_k3|top momentum | 1 | 4.02 | 2.27 | 0.195 | 6/7 | no |
| f02_k3|f06_k3|top momentum | 1 | 4.02 | 1.53 | 0.195 | 7/7 | no |
| f03a|f06_k3|top momentum | 1 | 3.87 | 1.62 | 0.267 | 7/7 | no |
| f01|f06_k3|top momentum | 1 | 3.84 | 1.87 | 0.294 | 6/7 | no |
| f11_k20|f20|top momentum | all | 3.74 | 1.90 | 0.001 | 7/7 | yes |
| f04z_k20|f06_k3|top momentum | 1 | 3.65 | 2.03 | 0.452 | 7/7 | no |
| f03b_k3|f06_k3|top momentum | 1 | 3.40 | 1.50 | 0.689 | 5/7 | no |
| f15|f06_k3|top momentum | 1 | 3.30 | 1.73 | 0.786 | 5/7 | no |
| f09_k3|f06_k3|top momentum | 1 | 3.26 | 2.01 | 0.833 | 6/7 | no |
| f04pct_k20|f05|top momentum | 1 | 2.99 | 1.71 | 0.974 | 5/7 | no |
| f12|f06_k10|top momentum | 1 | 2.99 | 2.48 | 0.974 | 7/7 | no |

Files: results/pairs_written.csv, pairs_sweep.csv, pairs_folds.csv, pairs_daily.csv
