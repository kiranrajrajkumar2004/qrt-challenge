# Restart, step 3: the books on the development walk-forward

Dev only, graded on slots 600-2015 (1,441 dates, 351,010 rows). Rules: CLAUDE.md, "Restart", step 3, with X = 90%; the choices it leaves open are in `books.py`'s docstring. Made by `python books.py`.

- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252). Points: the accuracy minus `sign(RET_1)`'s, x 100.
- Versions: A (one book for all groups) or B (one per group), with K = 3, 5 or all (uncapped).
- Marks: L passes the luck test (beats 9 of its 10 coin-flip copies), T has t of at least 2, P beats 95 of 100 placebos. A positive number passes "none".

## Yardsticks on the graded slots

| call | accuracy | Sharpe | thirds | excess Sharpe | excess by third | points by group (1/2/3/4) |
| --- | --- | --- | --- | --- | --- | --- |
| sign(RET_1) | 51.67% | 3.79 | 5.80 / 2.96 / 2.64 | +0.00 | +0.00 / +0.00 / +0.00 | +0.00 / +0.00 / +0.00 / +0.00 |
| always 1 | 50.76% | 1.22 | 0.85 / 2.20 / 0.49 | -1.65 | -3.72 / -0.15 / -1.35 | -1.91 / -0.80 / -0.02 / -1.22 |
| minus sign(RET_1) | 48.33% | -3.79 | -5.80 / -2.96 / -2.64 | -3.79 | -5.80 / -2.96 / -2.64 | -4.15 / -3.68 / -1.91 / -3.90 |
| fallback switch alone | 51.82% | 4.06 | 5.80 / 2.67 / 3.75 | +0.53 | +0.00 / -0.75 / +1.28 | +0.00 / +0.06 / +0.59 / -0.10 |

The fallback switch's choices, decisions per group (sign(RET_1) / always 1 / minus sign(RET_1) / no full window): g1 20 / 0 / 0 / 48; g2 33 / 11 / 0 / 24; g3 40 / 28 / 0 / 0; g4 36 / 6 / 0 / 26

## Excess Sharpe at floor 1.5 (marks: L luck test, T t-stat, P placebo)

| voting | stops | fallback | A3 | A5 | Aall | B3 | B5 | Ball |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| equal | off | off | +0.06 L | -0.48 L | -0.82 L | -0.12 L | -0.02 L | +0.00 L |
| equal | off | on | +0.09 L | -0.46 L | -0.82 L | +0.19 L | +0.27 L | +0.29 L |
| equal | on | off | +0.06 L | -0.49 L | -0.83 L | -0.15 L | -0.04 L | -0.02 L |
| equal | on | on | +0.10 L | -0.47 L | -0.82 L | +0.19 L | +0.26 L | +0.28 L |
| weighted | off | off | +0.00 L | -0.08 L | -0.33 L | -0.02 L | +0.08 L | +0.10 L |
| weighted | off | on | +0.02 L | -0.08 L | -0.33 L | +0.27 L | +0.36 L | +0.37 L |
| weighted | on | off | +0.00 L | -0.09 L | -0.34 L | -0.06 L | +0.04 L | +0.06 L |
| weighted | on | on | +0.01 L | -0.09 L | -0.34 L | +0.23 L | +0.32 L | +0.33 L |
| ranked | off | off | -0.01 L | -0.45 L | -0.51 L | +0.06 L | +0.07 L | +0.07 L |
| ranked | off | on | +0.01 L | -0.41 L | -0.50 L | +0.32 L | +0.32 L | +0.32 L |
| ranked | on | off | -0.01 L | -0.45 L | -0.51 L | +0.03 L | +0.04 L | +0.04 L |
| ranked | on | on | +0.01 L | -0.41 L | -0.50 L | +0.29 L | +0.30 L | +0.30 L |

## Excess Sharpe at floor 1.2 (marks: L luck test, T t-stat, P placebo)

| voting | stops | fallback | A3 | A5 | Aall | B3 | B5 | Ball |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| equal | off | off | -0.26 L | -0.48 L | -1.11 L | +0.03 L | +0.11 L | +0.23 L |
| equal | off | on | -0.21 L | -0.44 L | -1.08 L | +0.40 L | +0.32 L | +0.44 L |
| equal | on | off | -0.26 L | -0.49 L | -1.09 L | +0.04 L | +0.09 L | +0.22 L |
| equal | on | on | -0.21 L | -0.47 L | -1.07 L | +0.38 L | +0.29 L | +0.41 L |
| weighted | off | off | -0.19 L | -0.18 L | -0.44 L | +0.01 L | +0.23 L | +0.24 L |
| weighted | off | on | -0.17 L | -0.18 L | -0.43 L | +0.32 L | +0.45 L | +0.46 L |
| weighted | on | off | -0.19 L | -0.20 L | -0.44 L | -0.02 L | +0.19 L | +0.20 L |
| weighted | on | on | -0.17 L | -0.19 L | -0.43 L | +0.29 L | +0.42 L | +0.42 L |
| ranked | off | off | -0.27 L | -0.47 L | -0.35 L | -0.05 L | +0.02 L | +0.02 L |
| ranked | off | on | -0.24 L | -0.44 L | -0.33 L | +0.25 L | +0.26 L | +0.26 L |
| ranked | on | off | -0.27 L | -0.50 L | -0.38 L | -0.11 L | -0.04 L | -0.04 L |
| ranked | on | on | -0.24 L | -0.45 L | -0.36 L | +0.19 L | +0.23 L | +0.23 L |

## Points over `sign(RET_1)` at floor 1.5

| voting | stops | fallback | A3 | A5 | Aall | B3 | B5 | Ball |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| equal | off | off | +0.02 | -0.11 | -0.24 | +0.01 | +0.03 | +0.03 |
| equal | off | on | +0.03 | -0.11 | -0.24 | +0.11 | +0.12 | +0.12 |
| equal | on | off | +0.02 | -0.12 | -0.24 | +0.01 | +0.02 | +0.03 |
| equal | on | on | +0.03 | -0.12 | -0.24 | +0.10 | +0.12 | +0.12 |
| weighted | off | off | +0.01 | -0.02 | -0.09 | +0.04 | +0.06 | +0.06 |
| weighted | off | on | +0.01 | -0.02 | -0.09 | +0.13 | +0.15 | +0.15 |
| weighted | on | off | +0.01 | -0.03 | -0.09 | +0.03 | +0.05 | +0.05 |
| weighted | on | on | +0.01 | -0.03 | -0.10 | +0.12 | +0.14 | +0.14 |
| ranked | off | off | -0.00 | -0.12 | -0.14 | +0.06 | +0.06 | +0.06 |
| ranked | off | on | +0.00 | -0.11 | -0.14 | +0.14 | +0.15 | +0.15 |
| ranked | on | off | -0.00 | -0.12 | -0.14 | +0.05 | +0.06 | +0.06 |
| ranked | on | on | +0.00 | -0.11 | -0.14 | +0.13 | +0.14 | +0.14 |

## Points over `sign(RET_1)` at floor 1.2

| voting | stops | fallback | A3 | A5 | Aall | B3 | B5 | Ball |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| equal | off | off | -0.07 | -0.12 | -0.33 | +0.06 | +0.08 | +0.10 |
| equal | off | on | -0.06 | -0.11 | -0.33 | +0.17 | +0.15 | +0.16 |
| equal | on | off | -0.07 | -0.12 | -0.33 | +0.06 | +0.07 | +0.09 |
| equal | on | on | -0.06 | -0.12 | -0.32 | +0.16 | +0.13 | +0.15 |
| weighted | off | off | -0.05 | -0.04 | -0.12 | +0.06 | +0.10 | +0.10 |
| weighted | off | on | -0.04 | -0.04 | -0.12 | +0.15 | +0.17 | +0.17 |
| weighted | on | off | -0.05 | -0.05 | -0.12 | +0.05 | +0.09 | +0.09 |
| weighted | on | on | -0.05 | -0.05 | -0.12 | +0.14 | +0.16 | +0.16 |
| ranked | off | off | -0.08 | -0.12 | -0.10 | +0.04 | +0.06 | +0.06 |
| ranked | off | on | -0.07 | -0.11 | -0.09 | +0.13 | +0.13 | +0.13 |
| ranked | on | off | -0.08 | -0.13 | -0.10 | +0.02 | +0.04 | +0.04 |
| ranked | on | on | -0.07 | -0.12 | -0.10 | +0.11 | +0.12 | +0.12 |

## The four ways to judge luck

Passes: real versions and combinations that pass (of 144; at floor 1.5 / 1.2). False-pass rate: the share of no-edge books (100 placebos of each real book's own daily excess) that the way passes, averaged over the 144 (lowest and highest in brackets).

| way | passes | at 1.5 / 1.2 | false-pass rate |
| --- | --- | --- | --- |
| none | 70 | 39 / 31 | 49.0% (45%-53%) |
| luck | 144 | 72 / 72 | 91.6% (47%-100%) |
| t | 0 | 0 / 0 | 7.0% (2%-14%) |
| placebo | 0 | 0 / 0 | 8.5% (5%-13%) |

The luck test's bar (the copies' second-best excess Sharpe): median -1.41 (range -2.77 to +0.04). The placebo's bar (its 95th placebo): median +0.75.

## The best twelve (real), over time and by group

| version | combination | excess Sharpe | t | points | by third | points by group (1/2/3/4) | corr. with always 1 | rows voted | rows against `sign(RET_1)` | ways passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ball | 1.2 weighted, stops off, fallback on | +0.46 | +1.10 | +0.17 | -1.41 / -0.36 / +1.60 | +0.23 / -0.01 / +0.30 / +0.20 | 0.09 | 59% | 14.0% | none, luck |
| B5 | 1.2 weighted, stops off, fallback on | +0.45 | +1.07 | +0.17 | -1.41 / -0.36 / +1.58 | +0.22 / -0.01 / +0.30 / +0.20 | 0.08 | 59% | 14.0% | none, luck |
| Ball | 1.2 equal, stops off, fallback on | +0.44 | +1.04 | +0.16 | -1.42 / -0.10 / +1.39 | +0.25 / +0.02 / +0.27 / +0.14 | 0.09 | 58% | 14.6% | none, luck |
| Ball | 1.2 weighted, stops on, fallback on | +0.42 | +1.00 | +0.16 | -1.41 / -0.43 / +1.54 | +0.23 / -0.02 / +0.25 / +0.20 | 0.08 | 58% | 13.7% | none, luck |
| B5 | 1.2 weighted, stops on, fallback on | +0.42 | +1.00 | +0.16 | -1.41 / -0.43 / +1.54 | +0.22 / -0.01 / +0.25 / +0.20 | 0.08 | 58% | 13.7% | none, luck |
| Ball | 1.2 equal, stops on, fallback on | +0.41 | +0.99 | +0.15 | -1.42 / -0.17 / +1.37 | +0.25 / +0.01 / +0.24 / +0.14 | 0.09 | 57% | 14.3% | none, luck |
| B3 | 1.2 equal, stops off, fallback on | +0.40 | +0.95 | +0.17 | -1.42 / -0.26 / +1.39 | +0.26 / -0.03 / +0.32 / +0.14 | 0.09 | 57% | 14.2% | none, luck |
| B3 | 1.2 equal, stops on, fallback on | +0.38 | +0.91 | +0.16 | -1.42 / -0.33 / +1.39 | +0.26 / -0.03 / +0.29 / +0.14 | 0.09 | 56% | 13.9% | none, luck |
| Ball | 1.5 weighted, stops off, fallback on | +0.37 | +0.88 | +0.15 | -1.59 / -0.21 / +1.32 | +0.06 / -0.05 / +0.41 / +0.15 | 0.11 | 53% | 12.0% | none, luck |
| B5 | 1.5 weighted, stops off, fallback on | +0.36 | +0.85 | +0.15 | -1.59 / -0.21 / +1.29 | +0.02 / -0.04 / +0.41 / +0.15 | 0.11 | 53% | 12.0% | none, luck |
| Ball | 1.5 weighted, stops on, fallback on | +0.33 | +0.80 | +0.14 | -1.59 / -0.22 / +1.26 | +0.06 / -0.05 / +0.38 / +0.15 | 0.11 | 53% | 12.0% | none, luck |
| B5 | 1.5 ranked, stops off, fallback on | +0.32 | +0.77 | +0.15 | -1.55 / -0.21 / +1.23 | +0.10 / -0.05 / +0.40 / +0.12 | 0.11 | 52% | 12.0% | none, luck |

## The coin-flip copies' books (10 per version and combination)

| version | floor | median excess Sharpe | best | share above 0 | median points |
| --- | --- | --- | --- | --- | --- |
| A3 | 1.5 | -2.06 | -0.95 | 0% | -0.63 |
| A3 | 1.2 | -2.87 | -2.11 | 0% | -1.27 |
| A5 | 1.5 | -2.07 | -0.95 | 0% | -0.73 |
| A5 | 1.2 | -2.91 | -2.12 | 0% | -1.31 |
| Aall | 1.5 | -2.07 | -0.95 | 0% | -0.73 |
| Aall | 1.2 | -2.92 | -2.12 | 0% | -1.31 |
| B3 | 1.5 | -0.90 | +0.38 | 10% | -0.19 |
| B3 | 1.2 | -1.71 | -1.07 | 0% | -0.53 |
| B5 | 1.5 | -0.89 | +0.38 | 10% | -0.19 |
| B5 | 1.2 | -1.71 | -1.07 | 0% | -0.53 |
| Ball | 1.5 | -0.89 | +0.38 | 10% | -0.19 |
| Ball | 1.2 | -1.71 | -1.07 | 0% | -0.53 |

## What the real books hold

| unit | floor | books | members (median, uncapped) | most often first | most often held | halved | out |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all | 1.5 | 68 | 5 | f10_k20|f39_top 18, f33|f39_top 12, f23 10 | f34_k10|f39_top 41, f01|f17_top 29, f29 28, f10_k20|f39_top 26 | 1% | 0% |
| all | 1.2 | 68 | 6 | f10_k20|f39_top 18, f33|f39_top 12, f23 10 | f34_k10|f39_top 41, f01|f17_top 31, f29 28, f28 26 | 2% | 0% |
| 1 | 1.5 | 19 | 3 | f15 11, f33 6, f23 1 | f15 13, f33 12, f09 7, f03a 5 | 0% | 0% |
| 1 | 1.2 | 20 | 4 | f15 10, f33 6, P1 2 | f33 15, f01 10, f15 10, f09 10 | 0% | 0% |
| 2 | 1.5 | 44 | 2 | f29 30, f24 5, f23 3 | f29 35, f34 17, f35 15, f16 11 | 2% | 0% |
| 2 | 1.2 | 44 | 3 | f29 33, f24 5, f23 3 | f29 36, f34 34, f35 23, f16 19 | 4% | 0% |
| 3 | 1.5 | 63 | 1 | f15|f14_top 37, f27_h1 11, f27_h2|f14_bottom 9 | f15|f14_top 40, f27_h2|f14_bottom 20, f27_h1 15, f24|f14_top 8 | 24% | 2% |
| 3 | 1.2 | 68 | 2 | f15|f14_top 38, f27_h1 16, f27_h2|f14_bottom 8 | f27_h2|f14_bottom 52, f15|f14_top 40, f27_h1 25, f24|f14_top 10 | 23% | 2% |
| 4 | 1.5 | 42 | 2 | f33|f20_top 26, f29 15, f15 1 | f33|f20_top 35, f29 32, f35|f20_top 7, f13z 7 | 0% | 0% |
| 4 | 1.2 | 42 | 3 | f33|f20_top 24, f29 18 | f33|f20_top 36, f29 33, f13z 14, f35|f20_top 11 | 0% | 0% |

Run time: 2.7 min. Files: results/books_walks.csv (every walk, real and copies), results/books_luck.csv (the four ways per real walk), results/books_daily.csv (daily P&L of the real walks and the yardsticks), results/books_members.csv (the real books' members).
