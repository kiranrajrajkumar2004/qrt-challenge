# Step 4 DRAFT: the book

DRAFT: nothing is frozen and no pick rule is written (Kiran's call). Dev folds only; sealed block closed.

- 18 candidates passed steps 2-3; 5 joined the book. 16 s.
- Book, all groups, four folds pooled: accuracy 51.74%, Sharpe 4.00, t 7.18, excess over always 1 t 2.88, corr with always 1 0.03.
- Yardsticks: always 1 50.74% (Sharpe 1.09), sign(RET_1) momentum 51.18% (Sharpe 2.58).
- Gates: 7/7. Halves: folds 0-1 Sharpe 3.00, folds 2-3 5.03.
- Break it (without f04mm_k5|f06_k3|top|1): Sharpe 3.62, gates 7/7.
- Deflated Sharpe against all 2395 tries of steps 2-3: 0.804 (Sharpe to beat 3.51). PBO over the candidates: 0.05.

## Accuracy by fold (%)

| group | fold 0 | fold 1 | fold 2 | fold 3 | all |
| --- | --- | --- | --- | --- | --- |
| all | 51.34 | 51.32 | 52.10 | 52.22 | 51.74 |
| 1 | 51.45 | 51.11 | 53.05 | 54.60 | 52.56 |
| 2 | 51.44 | 50.16 | 51.16 | 51.59 | 51.09 |
| 3 | 50.86 | 52.02 | 51.35 | 50.80 | 51.26 |
| 4 | 51.62 | 52.05 | 52.93 | 51.83 | 52.10 |

## Versions, for comparison only (Kiran writes the pick rule)

| version | members | accuracy % | Sharpe | excess t | excess t by fold | gates |
| --- | --- | --- | --- | --- | --- | --- |
| draft book | 5 | 51.74 | 4.00 | 2.88 | 0.5 / 0.3 / 2.2 / 2.6 | 7/7 |
| no pairs | 2 | 51.57 | 3.31 | 2.43 | 0.4 / -0.1 / 2.2 / 2.3 | 7/7 |
| shared members only | 2 | 51.20 | 3.00 | 1.61 | -0.1 / -0.3 / 1.6 / 1.8 | 7/7 |
| sign(RET_1) momentum alone | 1 | 51.18 | 2.58 | 1.54 | 0.5 / -0.8 / 1.8 / 1.5 | 7/7 |

## Candidates in joining order

| # | candidate | direction | rank Sharpe | corr with book | book Sharpe after | joined | why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | f04mm_k5|f06_k3|top|1 | momentum | 5.22 | - | 2.33 | yes | first: best floor Sharpe |
| 2 | f11_k20|f20|top|all | momentum | 3.74 | 0.21 | 3.01 | yes | joined |
| 3 | f12|all | momentum | 2.58 | 0.20 | 3.36 | yes | joined |
| 4 | f13pct_k5|all | momentum | 2.22 | 0.55 | 3.00 | no | correlated with the book |
| 5 | f13z_k20|all | momentum | 2.20 | 0.70 | 2.82 | no | correlated with the book |
| 6 | f15|all | momentum | 2.18 | 0.69 | 2.99 | no | correlated with the book |
| 7 | f12|4 | momentum | 2.03 | 0.41 | 3.45 | no | correlated with the book |
| 8 | f15|4 | momentum | 1.98 | 0.38 | 3.29 | no | does not raise the book's Sharpe |
| 9 | f09_k3|all | momentum | 1.96 | 0.57 | 2.50 | no | correlated with the book |
| 10 | f11_k20|all | momentum | 1.90 | 0.50 | 2.78 | no | correlated with the book |
| 11 | f13z_k5|4 | momentum | 1.81 | 0.31 | 3.47 | yes | joined |
| 12 | f13pct_k5|4 | momentum | 1.66 | 0.47 | 3.47 | no | correlated with the book |
| 13 | f07|3 | momentum | 1.48 | 0.01 | 4.00 | yes | joined |
| 14 | f04mm_k5|all | momentum | 1.08 | 0.36 | 2.07 | no | does not raise the book's Sharpe |
| 15 | f13mm_k5|4 | momentum | 0.91 | 0.19 | 3.85 | no | does not raise the book's Sharpe |
| 16 | f02_k20|4 | momentum | 0.81 | 0.09 | 3.64 | no | does not raise the book's Sharpe |
| 17 | f08_k10|all | momentum | 0.67 | 0.22 | 2.90 | no | does not raise the book's Sharpe |
| 18 | f09_k20|4 | momentum | 0.57 | 0.14 | 3.94 | no | does not raise the book's Sharpe |

Files: results/book_draft_members.csv, book_draft_folds.csv
