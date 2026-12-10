# Size tiers: can another feature beat sign(RET_1) inside a tier of today's move?

Dev rows only, from day 0 (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing. Made by `python ret1_tiers.py`; the method and the pass bars (written before the run) are in its docstring.

- Tries: 760 for A (candidates x 2 directions x 4 tiers x 5 group sets) and 440 for B (conditioners x 2 halves x 4 tiers x 5 group sets). At |t| of 3, about 1 in 700 tries passes by luck before the thirds are checked.

## What passed

Nothing passed either bar, pooled or in any group.

## The tiers

| today's move | share of rows % | all dev: sign(RET_1) % | always 1 % | third 1: sign(RET_1) % | always 1 % | third 2: sign(RET_1) % | always 1 % | third 3: sign(RET_1) % | always 1 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| under 0.1% | 35.0 | 50.58 | 50.56 | 51.06 | 51.51 | 50.86 | 49.82 | 50.21 | 50.94 |
| 0.1-0.25% | 35.0 | 51.69 | 50.93 | 53.89 | 51.47 | 51.55 | 51.05 | 51.06 | 50.63 |
| 0.25-0.5% | 21.8 | 53.52 | 51.00 | 56.22 | 51.96 | 53.09 | 50.48 | 52.59 | 51.00 |
| 0.5% or more | 8.2 | 54.99 | 51.26 | 58.25 | 52.77 | 54.26 | 50.59 | 53.48 | 50.91 |

## A. Replace sign(RET_1) inside a tier

Points: accuracy minus sign(RET_1)'s on the same rows. The thirds are for the better direction.

### Today's move under 0.1%

**All groups**

| candidate | momentum: minus sign(RET_1), points | t | reversal: points | t | the better one | differs from sign(RET_1) on % of rows | third 1: points | third 2: points | third 3: points | passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yesterday | -1.06 | -3.5 | -0.11 | -0.6 | reversal | 50.3 | -0.73 | +0.06 | -0.08 |  |
| 3-day | -0.66 | -3.2 | -0.51 | -1.0 | reversal | 56.9 | -0.59 | -0.24 | -0.72 |  |
| 5-day | -0.77 | -4.1 | -0.39 | -0.2 | reversal | 55.1 | +0.06 | +0.01 | -0.87 |  |
| 10-day | -0.17 | -1.2 | -0.99 | -2.9 | momentum | 46.7 | -0.43 | -0.98 | +0.60 |  |
| 20-day | -0.14 | -1.3 | -1.02 | -2.9 | momentum | 47.7 | -0.99 | -0.82 | +0.68 |  |
| biggest of 5 days | -1.03 | -4.7 | -0.14 | 0.5 | reversal | 50.5 | +0.02 | +0.25 | -0.51 |  |
| last real move | -0.89 | -3.8 | -0.27 | -0.4 | reversal | 52.4 | -0.18 | +0.03 | -0.57 |  |
| today vs its usual | -0.45 | -2.4 | -0.72 | -2.3 | momentum | 20.7 | -0.65 | -0.61 | -0.25 |  |
| up days of 10 | +0.08 | -0.5 | -1.24 | -3.6 | momentum | 37.6 | +0.38 | -1.05 | +0.97 |  |
| group today | -0.69 | -2.4 | -0.47 | -1.7 | reversal | 52.8 | -1.41 | +0.08 | -0.69 |  |
| group 5-day | -0.65 | -3.5 | -0.51 | -0.6 | reversal | 51.0 | -0.62 | -0.65 | -0.36 |  |
| other groups today | -0.46 | -1.9 | -0.64 | -2.4 | momentum | 46.5 | -0.66 | -0.80 | -0.11 |  |
| market 5-day | -0.43 | -3.1 | -0.73 | -1.0 | momentum | 49.6 | -1.21 | -1.06 | +0.33 |  |
| group breadth | -0.49 | -1.7 | -0.67 | -2.3 | momentum | 44.9 | -0.14 | -1.43 | +0.23 |  |
| today vs group | -0.48 | -2.2 | -0.69 | -2.3 | momentum | 27.8 | -0.94 | +0.08 | -0.83 |  |
| flow yesterday | -0.61 | -2.7 | -0.56 | -1.5 | reversal | 50.0 | -0.97 | -0.65 | -0.36 |  |
| group flow | -0.29 | -1.2 | -0.88 | -2.9 | momentum | 50.3 | -0.03 | -0.65 | -0.04 |  |
| flow today | -0.39 | -3.4 | +0.13 | 0.6 | reversal | 12.8 | -0.30 | +0.10 | +0.27 |  |
| always 1 | -0.02 | -0.4 | -1.15 | -3.5 | momentum | 50.0 | +0.45 | -1.03 | +0.74 |  |

### Today's move 0.1-0.25%

**All groups**

| candidate | momentum: minus sign(RET_1), points | t | reversal: points | t | the better one | differs from sign(RET_1) on % of rows | third 1: points | third 2: points | third 3: points | passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yesterday | -2.09 | -7.8 | -1.30 | -4.9 | reversal | 51.2 | -3.10 | -0.70 | -1.20 |  |
| 3-day | -1.17 | -6.8 | -2.21 | -6.3 | momentum | 30.0 | -3.24 | -1.83 | +0.10 |  |
| 5-day | -1.44 | -8.0 | -1.94 | -5.0 | momentum | 35.6 | -4.25 | -1.93 | -0.05 |  |
| 10-day | -0.98 | -5.4 | -2.41 | -7.0 | momentum | 39.7 | -3.02 | -1.31 | +0.01 |  |
| 20-day | -0.93 | -5.0 | -2.46 | -7.6 | momentum | 42.6 | -3.05 | -1.28 | +0.10 |  |
| biggest of 5 days | -1.56 | -7.9 | -1.83 | -4.9 | momentum | 43.2 | -4.50 | -2.16 | -0.02 |  |
| last real move | -0.89 | -6.5 | -2.50 | -6.9 | momentum | 22.3 | -2.62 | -0.91 | -0.27 |  |
| today vs its usual | -0.14 | -3.6 | -3.25 | -8.4 | momentum | 1.7 | -0.53 | -0.13 | +0.00 |  |
| up days of 10 | -0.94 | -5.3 | -2.45 | -7.4 | momentum | 37.1 | -2.34 | -1.41 | -0.05 |  |
| group today | -1.04 | -4.8 | -2.35 | -7.4 | momentum | 40.2 | -2.60 | -1.36 | -0.23 |  |
| group 5-day | -1.22 | -5.8 | -2.17 | -6.5 | momentum | 46.7 | -3.98 | -1.35 | -0.16 |  |
| other groups today | -1.63 | -5.5 | -1.17 | -4.3 | reversal | 47.0 | -1.90 | -1.35 | -0.75 |  |
| market 5-day | -1.49 | -6.4 | -1.90 | -5.8 | momentum | 48.1 | -4.35 | -1.75 | -0.27 |  |
| group breadth | -1.11 | -5.4 | -2.28 | -7.0 | momentum | 39.2 | -2.68 | -1.36 | -0.34 |  |
| today vs group | -0.42 | -4.6 | -2.97 | -7.8 | momentum | 5.9 | -0.76 | -0.24 | -0.47 |  |
| flow yesterday | -1.68 | -6.5 | -1.70 | -6.5 | momentum | 50.3 | -3.88 | -1.62 | -0.99 |  |
| group flow | -1.43 | -5.6 | -1.96 | -6.8 | momentum | 50.1 | -4.37 | -0.77 | -0.99 |  |
| flow today | -0.52 | -4.2 | -0.19 | -2.7 | reversal | 13.9 | -1.31 | +0.10 | -0.05 |  |
| always 1 | -0.77 | -3.6 | -2.62 | -8.6 | momentum | 48.5 | -2.43 | -0.50 | -0.43 |  |

### Today's move 0.25-0.5%

**All groups**

| candidate | momentum: minus sign(RET_1), points | t | reversal: points | t | the better one | differs from sign(RET_1) on % of rows | third 1: points | third 2: points | third 3: points | passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yesterday | -3.63 | -9.2 | -3.41 | -8.2 | reversal | 52.3 | -6.71 | -2.56 | -2.56 |  |
| 3-day | -1.48 | -7.0 | -5.56 | -9.8 | momentum | 19.3 | -3.08 | -1.47 | -0.70 |  |
| 5-day | -2.15 | -8.5 | -4.89 | -8.9 | momentum | 26.6 | -5.41 | -2.43 | -0.30 |  |
| 10-day | -2.06 | -6.8 | -4.98 | -10.1 | momentum | 33.1 | -4.74 | -2.01 | -0.78 |  |
| 20-day | -2.31 | -7.2 | -4.73 | -10.1 | momentum | 37.6 | -4.63 | -2.35 | -1.14 |  |
| biggest of 5 days | -2.06 | -8.2 | -4.97 | -9.3 | momentum | 29.2 | -5.59 | -1.44 | -0.90 |  |
| last real move | -0.39 | -4.3 | -6.65 | -11.0 | momentum | 4.2 | -0.70 | -0.23 | -0.38 |  |
| today vs its usual | -0.03 | -2.8 | -7.00 | -11.2 | momentum | 0.1 | -0.10 | -0.02 | -0.01 |  |
| up days of 10 | -2.38 | -7.2 | -4.65 | -10.0 | momentum | 36.6 | -4.44 | -2.38 | -1.39 |  |
| group today | -2.07 | -7.5 | -4.96 | -9.5 | momentum | 32.1 | -4.39 | -1.84 | -1.15 |  |
| group 5-day | -2.53 | -7.9 | -4.50 | -8.9 | momentum | 43.1 | -6.75 | -2.47 | -0.53 |  |
| other groups today | -2.94 | -7.6 | -2.90 | -6.3 | reversal | 47.3 | -3.27 | -3.26 | -2.40 |  |
| market 5-day | -3.15 | -8.8 | -3.89 | -7.8 | momentum | 45.6 | -6.57 | -2.60 | -1.97 |  |
| group breadth | -2.19 | -7.6 | -4.84 | -9.4 | momentum | 33.2 | -4.68 | -1.77 | -1.36 |  |
| today vs group | -0.10 | -1.5 | -6.94 | -11.2 | momentum | 1.1 | +0.04 | -0.02 | -0.24 |  |
| flow yesterday | -4.11 | -10.4 | -2.92 | -7.4 | reversal | 49.9 | -5.43 | -2.71 | -1.90 |  |
| group flow | -3.46 | -8.1 | -3.58 | -8.8 | momentum | 49.8 | -6.73 | -2.88 | -2.38 |  |
| flow today | -0.92 | -5.1 | -0.53 | -3.7 | reversal | 14.7 | -1.82 | -0.38 | -0.05 |  |
| always 1 | -2.52 | -6.8 | -4.52 | -9.7 | momentum | 47.5 | -4.26 | -2.61 | -1.59 |  |

### Today's move 0.5% or more

**All groups**

| candidate | momentum: minus sign(RET_1), points | t | reversal: points | t | the better one | differs from sign(RET_1) on % of rows | third 1: points | third 2: points | third 3: points | passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yesterday | -4.97 | -7.0 | -5.01 | -4.8 | momentum | 44.9 | -6.42 | -4.97 | -3.95 |  |
| 3-day | -1.28 | -4.6 | -8.70 | -6.9 | momentum | 10.9 | -1.72 | -1.33 | -0.93 |  |
| 5-day | -2.30 | -5.0 | -7.68 | -6.5 | momentum | 19.3 | -4.19 | -2.91 | -0.36 |  |
| 10-day | -2.50 | -5.0 | -7.48 | -6.5 | momentum | 26.3 | -4.48 | -2.26 | -1.37 |  |
| 20-day | -3.00 | -5.3 | -6.98 | -6.3 | momentum | 32.1 | -5.54 | -2.50 | -1.74 |  |
| biggest of 5 days | -1.95 | -5.4 | -8.03 | -6.5 | momentum | 16.4 | -3.49 | -2.15 | -0.68 |  |
| last real move | -0.05 | -0.4 | -9.93 | -7.8 | momentum | 0.6 | -0.07 | -0.08 | +0.00 |  |
| today vs its usual | +0.00 | 0.5 | -9.98 | -7.8 | momentum | 0.0 | +0.01 | +0.01 | -0.01 |  |
| up days of 10 | -3.32 | -5.5 | -6.66 | -6.3 | momentum | 36.3 | -5.44 | -3.36 | -1.80 |  |
| group today | -2.36 | -4.9 | -7.62 | -6.6 | momentum | 19.8 | -4.23 | -2.64 | -0.79 |  |
| group 5-day | -3.74 | -5.2 | -6.24 | -6.0 | momentum | 34.5 | -7.66 | -4.47 | -0.26 |  |
| other groups today | -4.88 | -5.9 | -3.43 | -3.5 | reversal | 48.7 | -5.26 | -2.85 | -2.76 |  |
| market 5-day | -4.37 | -5.7 | -5.61 | -5.6 | momentum | 39.9 | -7.20 | -4.18 | -2.59 |  |
| group breadth | -2.47 | -4.7 | -7.51 | -6.5 | momentum | 23.2 | -4.58 | -2.64 | -0.84 |  |
| today vs group | -0.05 | -1.1 | -9.93 | -7.7 | momentum | 0.3 | +0.00 | -0.07 | -0.07 |  |
| flow yesterday | -4.70 | -6.0 | -5.28 | -6.0 | momentum | 49.7 | -7.45 | -5.42 | -2.05 |  |
| group flow | -5.01 | -5.6 | -4.97 | -5.6 | reversal | 50.5 | -8.39 | -3.68 | -3.92 |  |
| flow today | -1.17 | -3.0 | -1.34 | -2.8 | momentum | 13.8 | -2.59 | -1.13 | -0.21 |  |
| always 1 | -3.73 | -4.7 | -6.25 | -6.5 | momentum | 48.1 | -5.48 | -3.67 | -2.56 |  |

## B. Flip part of a tier

Each half: how often sign(RET_1) is right there. Below 50% in every third (and t of -3 or less) means calling the opposite on that half gains.

### Today's move under 0.1%

**All groups**

| conditioner | half | share of the tier % | sign(RET_1) right, all dev % | t | third 1 % | third 2 % | third 3 % | flip passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| group's way | the same way as today | 52.8 | 50.45 | 2.1 | 51.35 | 49.92 | 50.65 |  |
| group's way | the other way | 47.2 | 50.74 | 2.7 | 50.75 | 51.91 | 49.71 |  |
| other groups' way | the same way as today | 46.7 | 50.69 | 2.4 | 51.97 | 50.94 | 50.28 |  |
| other groups' way | the other way | 46.5 | 50.50 | 1.9 | 51.29 | 50.80 | 50.11 |  |
| yesterday's way | the same way as today | 50.3 | 50.10 | 0.7 | 50.72 | 49.94 | 50.08 |  |
| yesterday's way | the other way | 49.7 | 51.07 | 3.6 | 51.42 | 51.79 | 50.34 |  |
| 5-day trend before | the same way as today | 50.2 | 50.43 | 0.5 | 50.48 | 50.14 | 50.66 |  |
| 5-day trend before | the other way | 49.8 | 50.74 | 2.9 | 51.65 | 51.57 | 49.75 |  |
| 20-day trend before | the same way as today | 50.1 | 50.99 | 2.9 | 51.14 | 50.92 | 51.01 |  |
| 20-day trend before | the other way | 49.9 | 50.17 | 1.0 | 50.98 | 50.80 | 49.40 |  |
| flow yesterday | the same way as today | 50.0 | 50.56 | 1.1 | 50.95 | 50.65 | 50.36 |  |
| flow yesterday | the other way | 50.0 | 50.61 | 2.6 | 51.18 | 51.06 | 50.06 |  |
| flow today | the same way as today | 12.8 | 49.49 | -0.1 | 51.10 | 49.60 | 48.91 |  |
| flow today | the other way | 12.3 | 51.57 | 2.4 | 51.37 | 52.34 | 50.97 |  |
| 2-sd day | 2 sd or more | 0.0 | 0.00 | - | - | 0.00 | - |  |
| 2-sd day | under 2 sd | 100.0 | 50.58 | 3.4 | 51.06 | 50.86 | 50.21 |  |
| streak of 3 | 3 days the same way | 25.6 | 50.20 | -0.3 | 50.29 | 49.61 | 50.70 |  |
| streak of 3 | not | 74.4 | 50.71 | 3.9 | 51.34 | 51.29 | 50.04 |  |
| wild strategy | above the group's median volatility | 38.6 | 50.34 | 0.9 | 49.96 | 50.51 | 50.30 |  |
| wild strategy | at or below | 61.4 | 50.73 | 3.6 | 51.75 | 51.08 | 50.15 |  |
| fast strategy | above the group's median turnover | 48.2 | 50.47 | 1.9 | 50.92 | 50.89 | 49.98 |  |
| fast strategy | at or below | 51.4 | 50.68 | 2.9 | 51.13 | 50.83 | 50.42 |  |

### Today's move 0.1-0.25%

**All groups**

| conditioner | half | share of the tier % | sign(RET_1) right, all dev % | t | third 1 % | third 2 % | third 3 % | flip passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| group's way | the same way as today | 59.8 | 51.96 | 6.9 | 54.52 | 51.46 | 51.56 |  |
| group's way | the other way | 40.2 | 51.29 | 4.8 | 53.05 | 51.68 | 50.29 |  |
| other groups' way | the same way as today | 47.0 | 51.24 | 4.2 | 53.78 | 51.33 | 50.74 |  |
| other groups' way | the other way | 44.9 | 51.82 | 5.4 | 54.31 | 51.84 | 51.36 |  |
| yesterday's way | the same way as today | 51.2 | 51.27 | 5.2 | 52.97 | 50.68 | 51.18 |  |
| yesterday's way | the other way | 48.8 | 52.14 | 7.7 | 54.90 | 52.47 | 50.94 |  |
| 5-day trend before | the same way as today | 50.0 | 51.51 | 4.4 | 52.57 | 50.69 | 51.86 |  |
| 5-day trend before | the other way | 50.0 | 51.88 | 8.7 | 55.20 | 52.40 | 50.25 |  |
| 20-day trend before | the same way as today | 50.8 | 52.41 | 8.0 | 54.39 | 51.89 | 52.20 |  |
| 20-day trend before | the other way | 49.2 | 50.95 | 4.7 | 53.39 | 51.21 | 49.87 |  |
| flow yesterday | the same way as today | 49.7 | 51.71 | 6.7 | 53.91 | 51.50 | 51.14 |  |
| flow yesterday | the other way | 50.3 | 51.68 | 6.6 | 53.88 | 51.60 | 50.99 |  |
| flow today | the same way as today | 13.9 | 50.68 | 2.9 | 54.68 | 49.67 | 50.20 |  |
| flow today | the other way | 12.5 | 52.07 | 4.0 | 55.22 | 51.17 | 51.76 |  |
| 2-sd day | 2 sd or more | 0.5 | 50.73 | 0.2 | 20.00 | 53.33 | 49.61 |  |
| 2-sd day | under 2 sd | 99.5 | 51.70 | 8.8 | 53.91 | 51.54 | 51.07 |  |
| streak of 3 | 3 days the same way | 25.9 | 51.12 | 3.1 | 52.68 | 50.20 | 51.37 |  |
| streak of 3 | not | 74.1 | 51.89 | 8.7 | 54.35 | 52.02 | 50.96 |  |
| wild strategy | above the group's median volatility | 45.7 | 51.09 | 5.4 | 53.21 | 50.93 | 50.57 |  |
| wild strategy | at or below | 54.3 | 52.20 | 7.9 | 54.40 | 52.09 | 51.49 |  |
| fast strategy | above the group's median turnover | 49.8 | 52.01 | 8.3 | 53.99 | 52.29 | 51.12 |  |
| fast strategy | at or below | 49.6 | 51.39 | 5.8 | 53.78 | 50.82 | 51.04 |  |

### Today's move 0.25-0.5%

**All groups**

| conditioner | half | share of the tier % | sign(RET_1) right, all dev % | t | third 1 % | third 2 % | third 3 % | flip passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| group's way | the same way as today | 67.9 | 53.66 | 9.7 | 56.29 | 53.25 | 52.84 |  |
| group's way | the other way | 32.1 | 53.23 | 7.2 | 56.09 | 52.77 | 51.97 |  |
| other groups' way | the same way as today | 47.3 | 53.07 | 6.6 | 56.56 | 53.08 | 52.26 |  |
| other groups' way | the other way | 42.0 | 53.50 | 7.6 | 56.73 | 53.22 | 52.94 |  |
| yesterday's way | the same way as today | 52.3 | 53.26 | 8.5 | 56.17 | 52.45 | 52.50 |  |
| yesterday's way | the other way | 47.7 | 53.80 | 9.5 | 56.27 | 53.79 | 52.68 |  |
| 5-day trend before | the same way as today | 50.6 | 53.15 | 7.9 | 54.48 | 52.27 | 53.29 |  |
| 5-day trend before | the other way | 49.4 | 53.90 | 10.6 | 57.86 | 53.90 | 51.82 |  |
| 20-day trend before | the same way as today | 51.3 | 53.93 | 10.0 | 55.84 | 53.21 | 53.67 |  |
| 20-day trend before | the other way | 48.7 | 53.08 | 8.2 | 56.61 | 52.96 | 51.41 |  |
| flow yesterday | the same way as today | 49.9 | 52.93 | 8.0 | 55.40 | 52.75 | 51.88 |  |
| flow yesterday | the other way | 50.1 | 54.11 | 10.6 | 57.04 | 53.42 | 53.31 |  |
| flow today | the same way as today | 14.7 | 51.81 | 4.5 | 56.34 | 51.23 | 50.16 |  |
| flow today | the other way | 13.2 | 53.47 | 6.0 | 56.08 | 53.20 | 52.55 |  |
| 2-sd day | 2 sd or more | 7.8 | 54.78 | 6.7 | 58.52 | 54.06 | 54.59 |  |
| 2-sd day | under 2 sd | 92.2 | 53.41 | 10.8 | 56.12 | 53.00 | 52.39 |  |
| streak of 3 | 3 days the same way | 26.5 | 53.04 | 4.9 | 55.05 | 52.15 | 52.77 |  |
| streak of 3 | not | 73.5 | 53.69 | 11.0 | 56.68 | 53.42 | 52.52 |  |
| wild strategy | above the group's median volatility | 61.7 | 53.04 | 8.2 | 55.50 | 52.50 | 52.50 |  |
| wild strategy | at or below | 38.3 | 54.28 | 10.1 | 57.08 | 54.06 | 52.74 |  |
| fast strategy | above the group's median turnover | 51.3 | 53.95 | 11.8 | 56.89 | 53.19 | 53.27 |  |
| fast strategy | at or below | 47.8 | 53.08 | 7.4 | 55.47 | 52.97 | 51.95 |  |

### Today's move 0.5% or more

**All groups**

| conditioner | half | share of the tier % | sign(RET_1) right, all dev % | t | third 1 % | third 2 % | third 3 % | flip passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| group's way | the same way as today | 80.2 | 54.75 | 7.0 | 57.96 | 53.82 | 53.60 |  |
| group's way | the other way | 19.8 | 55.96 | 6.0 | 59.23 | 55.71 | 52.73 |  |
| other groups' way | the same way as today | 48.7 | 53.52 | 4.2 | 59.74 | 52.58 | 52.41 |  |
| other groups' way | the other way | 38.9 | 56.27 | 5.8 | 59.44 | 56.32 | 54.89 |  |
| yesterday's way | the same way as today | 55.1 | 54.55 | 4.8 | 58.86 | 53.22 | 52.78 |  |
| yesterday's way | the other way | 44.9 | 55.53 | 6.8 | 57.44 | 55.53 | 54.29 |  |
| 5-day trend before | the same way as today | 51.2 | 54.31 | 5.0 | 57.12 | 52.72 | 54.03 |  |
| 5-day trend before | the other way | 48.8 | 55.70 | 7.2 | 59.37 | 55.82 | 52.85 |  |
| 20-day trend before | the same way as today | 51.7 | 55.34 | 6.5 | 57.46 | 54.91 | 54.27 |  |
| 20-day trend before | the other way | 48.3 | 54.61 | 6.8 | 59.15 | 53.59 | 52.60 |  |
| flow yesterday | the same way as today | 50.3 | 55.26 | 6.1 | 58.98 | 53.13 | 54.81 |  |
| flow yesterday | the other way | 49.7 | 54.72 | 6.5 | 57.50 | 55.37 | 52.09 |  |
| flow today | the same way as today | 15.5 | 54.33 | 4.9 | 58.69 | 53.68 | 52.41 |  |
| flow today | the other way | 13.8 | 54.23 | 4.3 | 60.54 | 53.95 | 50.73 |  |
| 2-sd day | 2 sd or more | 35.5 | 56.55 | 7.2 | 60.10 | 55.81 | 55.12 |  |
| 2-sd day | under 2 sd | 64.5 | 54.13 | 6.1 | 57.35 | 53.43 | 52.46 |  |
| streak of 3 | 3 days the same way | 28.2 | 54.50 | 4.5 | 58.15 | 51.70 | 54.63 |  |
| streak of 3 | not | 71.8 | 55.18 | 7.4 | 58.29 | 55.23 | 53.03 |  |
| wild strategy | above the group's median volatility | 85.1 | 54.39 | 7.4 | 57.48 | 53.40 | 53.41 |  |
| wild strategy | at or below | 14.9 | 58.44 | 7.2 | 61.36 | 58.95 | 54.00 |  |
| fast strategy | above the group's median turnover | 48.7 | 55.67 | 7.9 | 59.23 | 55.07 | 53.88 |  |
| fast strategy | at or below | 48.3 | 54.36 | 4.4 | 57.37 | 53.57 | 53.04 |  |

Per group: results/ret1_tiers_replace.csv, ret1_tiers_flip.csv, ret1_tiers_replace_passes.csv, ret1_tiers_flip_passes.csv.
