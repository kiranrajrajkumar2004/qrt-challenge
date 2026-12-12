# Restart, step 2: the grid (v2) on dev

Dev rows only (time 0-2015); the sealed block stays closed. Rules: CLAUDE.md, "Restart", step 2 (v2); the choices it leaves open are in `grid.py`'s docstring. Made by `python grid.py`.

- 68 decisions (slots 600-2007, every 21), each on the 600 slots before it. B in a group starts once the group is there for the whole window: g1 20 windows, g2 44 windows, g3 68 windows, g4 42 windows.
- A cell survives when its floor (lowest Sharpe of its 3 x 3 neighbours) is at least the bar, it has 10 dates with a vote, its drawdown at 15% a year is under 30% (40% at Sharpe 2.5+), and its correlation with always 1 is under 0.5. Two bars, 1.5 and 1.2, side by side.
- Share = (survivors in the dominant direction - in the other) / cells per direction. A series has a setting when its share is above 0.
- 10 random copies of every series (coin flips: its direction flipped at random per 30-slot block at its feature's level; the partner kept), through the same grid.

## Series

| unit | singles | written pairs | sweep tries | all |
| --- | --- | --- | --- | --- |
| all | 19 | 1 | 27 | 47 |
| 1 | 20 | 1 | 1 | 22 |
| 2 | 13 | 0 | 3 | 16 |
| 3 | 5 | 2 | 4 | 11 |
| 4 | 14 | 0 | 4 | 18 |

## Settings, real against copies

Real: the share of series-windows with a setting, and series with a setting per window (median). Copies: the share of copy series-windows with a setting. Copy level: the best floor only 5% of copy series reach in a window (the Alpha Plan's A floor; printed, not used). Real median best floor: the median over series-windows of a series' highest floor.

| unit | windows | series | bar | real: with a setting | real: per window | copies: with a setting | copy level | real median best floor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 68 | 47 | 1.5 | 71.0% | 35 | 4.6% | 1.50 | 2.60 |
| all | 68 | 47 | 1.2 | 76.4% | 39 | 11.1% | 1.50 | 2.60 |
| 1 | 20 | 22 | 1.5 | 38.6% | 6 | 0.8% | 1.15 | 1.35 |
| 1 | 20 | 22 | 1.2 | 55.9% | 12 | 3.8% | 1.15 | 1.35 |
| 2 | 44 | 16 | 1.5 | 50.4% | 7 | 4.2% | 1.47 | 1.60 |
| 2 | 44 | 16 | 1.2 | 69.3% | 12 | 11.9% | 1.47 | 1.60 |
| 3 | 68 | 11 | 1.5 | 24.6% | 3 | 1.2% | 1.21 | 0.91 |
| 3 | 68 | 11 | 1.2 | 34.4% | 4 | 4.9% | 1.21 | 0.91 |
| 4 | 42 | 18 | 1.5 | 39.3% | 6 | 2.6% | 1.35 | 1.33 |
| 4 | 42 | 18 | 1.2 | 52.4% | 9 | 8.4% | 1.35 | 1.33 |

## Bar 1.5: the series most often in a unit's top 5 by share

Top 5: the window's five highest shares above 0 (ties: the higher floor). Setting: the most common direction, lookback and t among its settings.

| unit | series | windows in top 5 | windows with a setting | median share | median floor | setting |
| --- | --- | --- | --- | --- | --- | --- |
| all | f33|f39_top | 49 | 68 | 1.00 | 5.37 | mom, k -, t 0.15 |
| all | f10_k20|f39_top | 44 | 68 | 1.00 | 5.70 | mom, k -, t 0.45 |
| all | f09_k20|f39_top | 42 | 68 | 1.00 | 5.82 | mom, k -, t 0.15 |
| all | f16_k20|f39_top | 39 | 68 | 1.00 | 5.74 | mom, k -, t 0.00 |
| all | f32_k20|f39_top | 23 | 68 | 1.00 | 5.32 | mom, k -, t 0.35 |
| all | f29 | 20 | 68 | 1.00 | 4.73 | mom, k -, t 0.20 |
| all | f23 | 18 | 68 | 1.00 | 4.08 | mom, k -, t 0.25 |
| all | f15 | 18 | 68 | 1.00 | 4.38 | mom, k -, t 0.35 |
| 1 | f15 | 19 | 19 | 1.00 | 2.29 | mom, k -, t 0.45 |
| 1 | P1 | 14 | 14 | 1.00 | 2.22 | mom, k -, t 0.00 |
| 1 | f23 | 14 | 15 | 0.80 | 2.37 | mom, k -, t 0.00 |
| 1 | f33 | 12 | 12 | 1.00 | 2.54 | mom, k -, t 0.00 |
| 1 | f29 | 10 | 12 | 0.80 | 1.86 | mom, k -, t 0.35 |
| 1 | f24 | 3 | 10 | 1.00 | 1.83 | mom, k -, t 0.30 |
| 2 | f29 | 44 | 44 | 1.00 | 3.30 | mom, k -, t 0.05 |
| 2 | f23 | 40 | 44 | 1.00 | 2.55 | mom, k -, t 0.00 |
| 2 | f24 | 37 | 44 | 1.00 | 2.91 | mom, k -, t 0.45 |
| 2 | f33 | 35 | 40 | 0.70 | 2.01 | mom, k -, t 0.35 |
| 2 | f15 | 34 | 41 | 1.00 | 2.79 | mom, k -, t 0.30 |
| 2 | f34 | 12 | 19 | 0.85 | 1.81 | mom, k 20, t 0.00 |
| 2 | f35 | 4 | 23 | 0.70 | 1.78 | mom, k -, t 0.20 |
| 2 | f32 | 4 | 14 | 0.38 | 1.81 | mom, k 3, t 0.25 |
| 3 | f24|f14_top | 48 | 48 | 1.00 | 4.31 | mom, k 3, t 0.20 |
| 3 | f15|f14_top | 47 | 47 | 1.00 | 4.66 | mom, k 3, t 0.45 |
| 3 | f35 | 34 | 34 | 1.00 | 3.30 | mom, k -, t 0.35 |
| 3 | f27_h2|f14_bottom | 20 | 20 | 0.20 | 1.90 | mom, k 10, t 0.30 |
| 3 | f13z_k5|f14_top | 19 | 19 | 0.37 | 5.22 | mom, k 3, t 0.15 |
| 3 | f27_h1 | 15 | 15 | 0.20 | 1.78 | mom, k -, t 0.25 |
| 3 | P4 | 1 | 1 | 0.03 | 1.53 | mom, k 20, t 0.20 |
| 4 | f29 | 39 | 42 | 0.80 | 2.88 | mom, k -, t 0.00 |
| 4 | f33|f20_top | 37 | 37 | 1.00 | 2.77 | mom, k -, t 0.35 |
| 4 | f23 | 34 | 34 | 1.00 | 2.27 | mom, k -, t 0.25 |
| 4 | f24 | 22 | 29 | 1.00 | 2.21 | mom, k -, t 0.25 |
| 4 | f35|f20_top | 20 | 28 | 1.00 | 2.34 | mom, k -, t 0.00 |
| 4 | f33 | 11 | 23 | 0.70 | 2.33 | mom, k -, t 0.35 |
| 4 | f15 | 9 | 21 | 1.00 | 2.39 | mom, k -, t 0.35 |

## Bar 1.2: the series most often in a unit's top 5 by share

Top 5: the window's five highest shares above 0 (ties: the higher floor). Setting: the most common direction, lookback and t among its settings.

| unit | series | windows in top 5 | windows with a setting | median share | median floor | setting |
| --- | --- | --- | --- | --- | --- | --- |
| all | f33|f39_top | 49 | 68 | 1.00 | 5.37 | mom, k -, t 0.15 |
| all | f10_k20|f39_top | 44 | 68 | 1.00 | 5.70 | mom, k -, t 0.45 |
| all | f09_k20|f39_top | 42 | 68 | 1.00 | 5.82 | mom, k -, t 0.15 |
| all | f16_k20|f39_top | 39 | 68 | 1.00 | 5.74 | mom, k -, t 0.00 |
| all | f32_k20|f39_top | 23 | 68 | 1.00 | 5.32 | mom, k -, t 0.35 |
| all | f29 | 20 | 68 | 1.00 | 4.73 | mom, k -, t 0.20 |
| all | f23 | 18 | 68 | 1.00 | 4.08 | mom, k -, t 0.25 |
| all | f15 | 18 | 68 | 1.00 | 4.38 | mom, k -, t 0.35 |
| 1 | P1 | 20 | 20 | 1.00 | 1.68 | mom, k -, t 0.00 |
| 1 | f15 | 20 | 20 | 1.00 | 2.17 | mom, k -, t 0.45 |
| 1 | f23 | 19 | 19 | 1.00 | 2.04 | mom, k -, t 0.00 |
| 1 | f33 | 13 | 15 | 1.00 | 2.39 | mom, k -, t 0.00 |
| 1 | f29 | 12 | 18 | 0.80 | 1.72 | mom, k -, t 0.35 |
| 1 | f24 | 9 | 16 | 1.00 | 1.71 | mom, k -, t 0.30 |
| 1 | f01 | 2 | 11 | 0.40 | 1.59 | mom, k -, t 0.00 |
| 2 | f29 | 44 | 44 | 1.00 | 3.30 | mom, k -, t 0.05 |
| 2 | f33 | 40 | 44 | 1.00 | 1.99 | mom, k -, t 0.35 |
| 2 | f23 | 37 | 44 | 1.00 | 2.55 | mom, k -, t 0.00 |
| 2 | f24 | 35 | 44 | 1.00 | 2.91 | mom, k -, t 0.45 |
| 2 | f15 | 34 | 44 | 1.00 | 2.69 | mom, k -, t 0.30 |
| 2 | f34 | 11 | 37 | 0.50 | 1.53 | mom, k 20, t 0.45 |
| 2 | f10 | 6 | 36 | 0.21 | 1.54 | mom, k 3, t 0.00 |
| 2 | f35 | 5 | 35 | 1.00 | 1.66 | mom, k -, t 0.20 |
| 3 | f27_h2|f14_bottom | 51 | 52 | 0.17 | 1.42 | mom, k 10, t 0.30 |
| 3 | f15|f14_top | 50 | 50 | 1.00 | 4.55 | mom, k 3, t 0.00 |
| 3 | f24|f14_top | 50 | 50 | 1.00 | 4.13 | mom, k 3, t 0.20 |
| 3 | f35 | 35 | 35 | 1.00 | 3.23 | mom, k -, t 0.35 |
| 3 | f13z_k5|f14_top | 30 | 30 | 0.47 | 5.14 | mom, k 3, t 0.15 |
| 3 | f27_h1 | 25 | 25 | 0.30 | 1.57 | mom, k -, t 0.25 |
| 3 | P4 | 5 | 6 | 0.06 | 1.42 | mom, k 20, t 0.20 |
| 3 | f30 | 4 | 5 | 0.03 | 1.24 | rev, k 20, t 0.00 |
| 4 | f29 | 40 | 42 | 1.00 | 2.88 | mom, k -, t 0.00 |
| 4 | f33|f20_top | 40 | 40 | 1.00 | 2.68 | mom, k -, t 0.35 |
| 4 | f23 | 37 | 37 | 1.00 | 2.21 | mom, k -, t 0.25 |
| 4 | f24 | 21 | 36 | 1.00 | 2.06 | mom, k -, t 0.25 |
| 4 | f35|f20_top | 20 | 34 | 1.00 | 2.14 | mom, k -, t 0.00 |
| 4 | f15 | 19 | 35 | 1.00 | 1.99 | mom, k -, t 0.35 |
| 4 | f33 | 16 | 31 | 1.00 | 2.04 | mom, k -, t 0.35 |

## Over time: series with a setting per window (median), by third of the decisions

| unit | bar | decisions 1-23 | 24-46 | 47-68 |
| --- | --- | --- | --- | --- |
| all | 1.5 | 41 | 25 | 33 |
| all | 1.2 | 41 | 28 | 38 |
| 1 | 1.5 | - | - | 6 |
| 1 | 1.2 | - | - | 12 |
| 2 | 1.5 | - | 6 | 11 |
| 2 | 1.2 | - | 9 | 13 |
| 3 | 1.5 | 4 | 3 | 1 |
| 3 | 1.2 | 5 | 4 | 2 |
| 4 | 1.5 | - | 3 | 9 |
| 4 | 1.2 | - | 6 | 13 |

Run time: 2.2 min. Files: results/grid_series.csv (real), results/grid_copies.csv (10 copies).
