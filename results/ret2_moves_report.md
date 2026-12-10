# Today and yesterday together: the 2-day move and tomorrow's direction

Dev rows only, from day 0 (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing. Made by `python ret2_moves.py`; the method is in its docstring.

- Coin-flip lines over all dev (the share of up days tomorrow): group 1 50.2%; group 2 51.1%; group 3 50.9%; group 4 50.9%. After a down call the line is 100% minus that. Lift is in points above the line; t is over dates; |t| below 2 reads as a coin flip.

## 1. The calls side by side

Each call against today's call, sign(RET_1), on the same rows. Thirds: time 0-671, 672-1343, 1344-2015.

**Group 1**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 52.08 | +0.00 | - | - | - | - | 51.36 | +0.00 | - | 52.45 | +0.00 | - |
| yesterday alone: sign(RET_2) | 48.3 | 48.0 | 50.14 | -1.94 | -3.1 | - | - | - | 49.26 | -2.10 | -2.4 | 50.59 | -1.85 | -2.3 |
| 2-day: sign(RET_1 + RET_2) | 24.9 | 48.9 | 51.51 | -0.57 | -1.4 | - | - | - | 50.17 | -1.19 | -2.1 | 52.20 | -0.24 | -0.5 |
| 3-day: sign(RET_1 + RET_2 + RET_3) | 30.6 | 49.1 | 51.53 | -0.55 | -1.2 | - | - | - | 50.15 | -1.21 | -1.9 | 52.24 | -0.21 | -0.3 |
| 5-day: sign(RET_1 + ... + RET_5) | 35.3 | 49.7 | 51.86 | -0.22 | -0.4 | - | - | - | 49.91 | -1.45 | -2.0 | 52.86 | +0.42 | 0.6 |
| today vs group | 14.3 | 46.4 | 51.04 | -1.04 | -4.2 | - | - | - | 51.10 | -0.26 | -0.8 | 51.00 | -1.44 | -4.3 |
| yesterday vs group, alone | 48.9 | 47.8 | 49.88 | -2.19 | -3.9 | - | - | - | 49.13 | -2.23 | -2.6 | 50.27 | -2.17 | -3.0 |
| 2-day vs group | 29.0 | 47.3 | 50.53 | -1.54 | -3.9 | - | - | - | 49.75 | -1.61 | -2.9 | 50.93 | -1.51 | -2.9 |
| always 1 |  |  | 50.17 |  |  | - |  |  | 50.42 |  |  | 50.04 |  |  |

**Group 2**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 52.02 | +0.00 | - | 54.74 | +0.00 | - | 52.35 | +0.00 | - | 50.96 | +0.00 | - |
| yesterday alone: sign(RET_2) | 48.6 | 47.1 | 49.17 | -2.85 | -6.6 | 51.20 | -3.54 | -3.4 | 48.48 | -3.87 | -6.0 | 49.34 | -1.62 | -2.4 |
| 2-day: sign(RET_1 + RET_2) | 24.5 | 47.9 | 51.01 | -1.02 | -3.8 | 53.66 | -1.09 | -1.7 | 50.91 | -1.44 | -3.6 | 50.39 | -0.57 | -1.4 |
| 3-day: sign(RET_1 + RET_2 + RET_3) | 30.6 | 48.5 | 51.10 | -0.93 | -2.9 | 52.96 | -1.79 | -2.4 | 50.57 | -1.79 | -3.8 | 51.14 | +0.18 | 0.4 |
| 5-day: sign(RET_1 + ... + RET_5) | 35.4 | 48.2 | 50.77 | -1.25 | -3.6 | 51.68 | -3.06 | -3.5 | 50.13 | -2.22 | -4.2 | 51.18 | +0.22 | 0.4 |
| today vs group | 12.0 | 48.8 | 51.74 | -0.29 | -2.0 | 54.23 | -0.51 | -1.7 | 52.25 | -0.10 | -0.5 | 50.55 | -0.41 | -1.8 |
| yesterday vs group, alone | 48.8 | 47.3 | 49.37 | -2.66 | -6.5 | 50.50 | -4.24 | -4.0 | 48.67 | -3.68 | -6.0 | 49.77 | -1.19 | -1.9 |
| 2-day vs group | 27.2 | 48.2 | 51.06 | -0.97 | -3.6 | 53.30 | -1.44 | -2.2 | 51.23 | -1.12 | -2.7 | 50.28 | -0.68 | -1.6 |
| always 1 |  |  | 51.09 |  |  | 52.30 |  |  | 50.35 |  |  | 51.53 |  |  |

**Group 3**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.87 | +0.00 | - | 54.01 | +0.00 | - | 52.06 | +0.00 | - | 49.55 | +0.00 | - |
| yesterday alone: sign(RET_2) | 49.0 | 47.6 | 49.54 | -2.33 | -6.3 | 49.57 | -4.44 | -6.7 | 49.17 | -2.89 | -5.0 | 49.90 | +0.35 | 0.5 |
| 2-day: sign(RET_1 + RET_2) | 24.9 | 48.0 | 50.86 | -1.01 | -4.4 | 52.24 | -1.77 | -4.4 | 50.78 | -1.28 | -3.5 | 49.58 | +0.03 | 0.1 |
| 3-day: sign(RET_1 + RET_2 + RET_3) | 30.8 | 47.3 | 50.19 | -1.68 | -6.2 | 50.93 | -3.08 | -6.5 | 49.65 | -2.41 | -5.5 | 49.99 | +0.44 | 0.9 |
| 5-day: sign(RET_1 + ... + RET_5) | 35.9 | 46.9 | 49.63 | -2.24 | -7.2 | 49.61 | -4.40 | -7.7 | 49.19 | -2.87 | -5.7 | 50.11 | +0.55 | 1.0 |
| today vs group | 10.8 | 49.5 | 51.77 | -0.10 | -0.9 | 53.62 | -0.39 | -1.7 | 52.04 | -0.02 | -0.1 | 49.66 | +0.10 | 0.5 |
| yesterday vs group, alone | 49.0 | 47.6 | 49.48 | -2.38 | -6.6 | 49.45 | -4.56 | -7.0 | 49.04 | -3.02 | -5.3 | 49.98 | +0.43 | 0.6 |
| 2-day vs group | 27.0 | 48.0 | 50.78 | -1.08 | -4.6 | 52.18 | -1.83 | -4.2 | 50.61 | -1.45 | -3.9 | 49.57 | +0.02 | 0.0 |
| always 1 |  |  | 50.93 |  |  | 50.97 |  |  | 50.91 |  |  | 50.91 |  |  |

**Group 4**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.98 | +0.00 | - | 55.02 | +0.00 | - | 51.30 | +0.00 | - | 52.01 | +0.00 | - |
| yesterday alone: sign(RET_2) | 48.2 | 48.0 | 50.07 | -1.92 | -3.7 | 50.61 | -4.42 | -2.4 | 49.99 | -1.31 | -1.8 | 50.02 | -1.98 | -2.6 |
| 2-day: sign(RET_1 + RET_2) | 24.8 | 48.6 | 51.27 | -0.72 | -2.2 | 54.31 | -0.71 | -0.6 | 50.60 | -0.70 | -1.4 | 51.27 | -0.74 | -1.5 |
| 3-day: sign(RET_1 + RET_2 + RET_3) | 30.7 | 48.9 | 51.28 | -0.70 | -1.8 | 54.18 | -0.84 | -0.7 | 50.61 | -0.69 | -1.2 | 51.32 | -0.69 | -1.2 |
| 5-day: sign(RET_1 + ... + RET_5) | 35.5 | 48.1 | 50.64 | -1.34 | -3.1 | 51.89 | -3.13 | -2.1 | 50.04 | -1.26 | -2.0 | 50.98 | -1.03 | -1.6 |
| today vs group | 12.4 | 49.0 | 51.75 | -0.24 | -1.5 | 54.03 | -1.00 | -1.5 | 51.33 | +0.04 | 0.2 | 51.66 | -0.35 | -1.5 |
| yesterday vs group, alone | 48.3 | 47.8 | 49.82 | -2.17 | -4.5 | 50.77 | -4.25 | -2.4 | 49.76 | -1.54 | -2.2 | 49.66 | -2.35 | -3.3 |
| 2-day vs group | 27.6 | 48.2 | 51.00 | -0.98 | -3.0 | 52.91 | -2.11 | -1.8 | 50.66 | -0.64 | -1.3 | 50.92 | -1.08 | -2.4 |
| always 1 |  |  | 50.94 |  |  | 55.04 |  |  | 50.09 |  |  | 50.90 |  |  |

**All groups**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.97 | +0.00 | - | 54.28 | +0.00 | - | 51.84 | +0.00 | - | 51.23 | +0.00 | - |
| yesterday alone: sign(RET_2) | 48.6 | 47.6 | 49.67 | -2.30 | -10.5 | 50.01 | -4.27 | -7.3 | 49.20 | -2.63 | -7.7 | 49.96 | -1.26 | -3.3 |
| 2-day: sign(RET_1 + RET_2) | 24.8 | 48.2 | 51.10 | -0.87 | -6.3 | 52.78 | -1.50 | -4.2 | 50.68 | -1.16 | -5.4 | 50.85 | -0.37 | -1.4 |
| 3-day: sign(RET_1 + RET_2 + RET_3) | 30.7 | 48.3 | 50.90 | -1.07 | -7.9 | 51.75 | -2.53 | -6.8 | 50.25 | -1.59 | -6.1 | 51.17 | -0.06 | -0.3 |
| 5-day: sign(RET_1 + ... + RET_5) | 35.6 | 48.0 | 50.54 | -1.43 | -9.6 | 50.30 | -3.98 | -8.5 | 49.80 | -2.04 | -7.5 | 51.29 | +0.06 | -0.0 |
| today vs group | 12.1 | 48.6 | 51.63 | -0.34 | -4.1 | 53.79 | -0.50 | -2.4 | 51.77 | -0.06 | -0.7 | 50.70 | -0.53 | -4.0 |
| yesterday vs group, alone | 48.7 | 47.6 | 49.60 | -2.37 | -11.3 | 49.82 | -4.46 | -7.8 | 49.14 | -2.70 | -8.3 | 49.93 | -1.30 | -3.7 |
| 2-day vs group | 27.5 | 48.0 | 50.86 | -1.11 | -7.5 | 52.49 | -1.80 | -4.7 | 50.68 | -1.16 | -5.2 | 50.42 | -0.81 | -3.3 |
| always 1 |  |  | 50.84 |  |  | 51.78 |  |  | 50.45 |  |  | 50.84 |  |  |

## 2. The 2-day move by size: does tomorrow go its way?

2-day move = today's move + yesterday's (RET_1 + RET_2).

**Group 1**

| size | rows | share of rows % | 2 days up: tomorrow up % | lift | t | 2 days down: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.1% | 20,051 | 29.1 | 50.5 | +0.3 | 0.0 | 49.5 | -0.3 | -1.1 | -0.0 | -0.6 |
| 0.1-0.25% | 22,280 | 32.4 | 51.7 | +1.5 | 2.1 | 50.7 | +0.9 | 0.9 | +1.2 | 2.8 |
| 0.25-0.5% | 16,925 | 24.6 | 52.5 | +2.3 | 2.9 | 52.1 | +2.2 | 1.5 | +2.3 | 3.6 |
| 0.5-1% | 7,698 | 11.2 | 54.3 | +4.1 | 2.2 | 55.0 | +5.2 | 1.3 | +4.7 | 2.6 |
| 1-2% | 1,633 | 2.4 | 47.8 | -2.4 | 0.6 | 56.7 | +6.9 | -0.2 | +2.7 | 0.5 |
| 2-5% | 221 | 0.3 | 27.7 | -22.4 | -0.7 | 59.8 | +10.0 | -0.2 | -7.5 | -0.6 |
| 5% or more | 2 | 0.0 | - | - | - | 100.0 | +50.2 | - | +50.2 | - |

**Group 2**

| size | rows | share of rows % | 2 days up: tomorrow up % | lift | t | 2 days down: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.1% | 23,519 | 22.8 | 51.1 | -0.0 | 0.4 | 49.3 | +0.4 | 0.4 | +0.2 | 0.5 |
| 0.1-0.25% | 29,722 | 28.8 | 51.6 | +0.5 | 1.0 | 49.8 | +0.9 | 1.7 | +0.7 | 1.8 |
| 0.25-0.5% | 29,077 | 28.1 | 52.3 | +1.2 | 1.5 | 49.9 | +1.0 | 1.2 | +1.1 | 2.3 |
| 0.5-1% | 17,025 | 16.5 | 53.5 | +2.4 | 3.2 | 50.7 | +1.8 | 2.3 | +2.1 | 2.8 |
| 1-2% | 3,736 | 3.6 | 52.0 | +0.9 | 0.2 | 51.7 | +2.8 | 1.0 | +1.8 | 0.4 |
| 2-5% | 276 | 0.3 | 51.0 | -0.1 | 0.8 | 52.1 | +3.2 | -0.2 | +1.3 | 0.3 |
| 5% or more | 3 | 0.0 | 50.0 | -1.1 | - | 100.0 | +51.1 | - | +16.3 | 0.5 |

**Group 3**

| size | rows | share of rows % | 2 days up: tomorrow up % | lift | t | 2 days down: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.1% | 27,905 | 20.3 | 50.5 | -0.5 | -1.1 | 49.0 | -0.0 | 0.4 | -0.3 | -0.8 |
| 0.1-0.25% | 37,019 | 27.0 | 51.4 | +0.5 | 0.8 | 49.9 | +0.8 | 0.9 | +0.7 | 1.8 |
| 0.25-0.5% | 39,810 | 29.0 | 51.5 | +0.6 | 1.3 | 50.0 | +0.9 | 0.5 | +0.7 | 1.8 |
| 0.5-1% | 25,897 | 18.9 | 53.1 | +2.2 | 2.5 | 50.4 | +1.4 | 2.3 | +1.8 | 2.1 |
| 1-2% | 6,025 | 4.4 | 54.1 | +3.2 | 1.2 | 52.1 | +3.1 | 1.7 | +3.1 | 1.0 |
| 2-5% | 676 | 0.5 | 58.9 | +8.0 | 1.1 | 49.6 | +0.5 | 1.7 | +5.1 | 1.6 |
| 5% or more | 11 | 0.0 | 62.5 | +11.6 | 0.7 | 66.7 | +17.6 | 0.5 | +13.2 | 1.0 |

**Group 4**

| size | rows | share of rows % | 2 days up: tomorrow up % | lift | t | 2 days down: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.1% | 27,038 | 28.9 | 51.4 | +0.4 | 0.4 | 49.0 | -0.0 | -0.4 | +0.2 | 0.1 |
| 0.1-0.25% | 30,835 | 32.9 | 51.7 | +0.7 | 0.6 | 51.3 | +2.2 | 4.2 | +1.5 | 3.3 |
| 0.25-0.5% | 23,940 | 25.6 | 53.1 | +2.2 | 3.3 | 50.5 | +1.4 | 1.4 | +1.8 | 3.0 |
| 0.5-1% | 10,363 | 11.1 | 53.1 | +2.2 | 1.9 | 49.7 | +0.7 | 1.7 | +1.5 | 1.6 |
| 1-2% | 1,458 | 1.6 | 52.7 | +1.8 | 1.2 | 55.7 | +6.7 | 1.8 | +4.2 | 1.5 |
| 2-5% | 54 | 0.1 | 42.1 | -8.8 | 0.4 | 56.2 | +7.2 | 0.3 | -4.1 | 0.6 |
| 5% or more | 4 | 0.0 | - | - | - | 100.0 | +50.9 | - | +50.9 | - |

**All groups**

| size | rows | share of rows % | 2 days up: tomorrow up % | lift | t | 2 days down: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.1% | 98,513 | 24.4 | 50.9 | +0.0 | 0.6 | 49.2 | -0.0 | 0.7 | +0.0 | 1.0 |
| 0.1-0.25% | 119,856 | 29.7 | 51.6 | +0.7 | 2.0 | 50.4 | +1.2 | 4.2 | +1.0 | 4.9 |
| 0.25-0.5% | 109,752 | 27.2 | 52.2 | +1.4 | 3.8 | 50.4 | +1.2 | 3.4 | +1.3 | 5.5 |
| 0.5-1% | 60,983 | 15.1 | 53.4 | +2.5 | 5.0 | 51.0 | +1.9 | 4.4 | +2.2 | 5.7 |
| 1-2% | 12,852 | 3.2 | 52.6 | +1.7 | 1.5 | 53.1 | +4.0 | 1.1 | +2.8 | 1.0 |
| 2-5% | 1,227 | 0.3 | 51.2 | +0.4 | 1.2 | 52.5 | +3.3 | 1.0 | +1.6 | 1.1 |
| 5% or more | 20 | 0.0 | 60.0 | +9.0 | 0.6 | 90.0 | +40.8 | 3.1 | +24.9 | 2.2 |

**The 2-day relative move** (today's and yesterday's moves, each minus its group's average that day)

**Group 1**

| size | rows | share of rows % | beat the group over 2 days: tomorrow up % | lift | t | lagged it: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.05% | 10,593 | 15.4 | 49.9 | -0.3 | -0.9 | 49.7 | -0.2 | -0.1 | -0.2 | -0.8 |
| 0.05-0.1% | 10,108 | 14.7 | 50.3 | +0.1 | -1.0 | 49.4 | -0.5 | -0.7 | -0.2 | -0.5 |
| 0.1-0.25% | 23,398 | 34.0 | 50.3 | +0.2 | 0.5 | 49.5 | -0.3 | 0.3 | -0.1 | -0.3 |
| 0.25-0.5% | 16,911 | 24.6 | 52.1 | +1.9 | 2.3 | 51.2 | +1.4 | 2.2 | +1.6 | 2.8 |
| 0.5-1% | 6,628 | 9.6 | 51.0 | +0.8 | 1.7 | 53.5 | +3.7 | 0.6 | +2.2 | 1.3 |
| 1-2% | 1,090 | 1.6 | 47.7 | -2.5 | 1.1 | 53.1 | +3.3 | -0.2 | +0.5 | 0.5 |
| 2% or more | 82 | 0.1 | 46.2 | -4.0 | 0.0 | 51.2 | +1.3 | 0.0 | -1.2 | -0.0 |

**Group 2**

| size | rows | share of rows % | beat the group over 2 days: tomorrow up % | lift | t | lagged it: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.05% | 12,242 | 11.8 | 51.5 | +0.4 | 0.8 | 49.5 | +0.6 | 0.7 | +0.5 | 0.9 |
| 0.05-0.1% | 11,520 | 11.1 | 51.9 | +0.8 | 0.4 | 49.8 | +0.9 | 0.8 | +0.8 | 1.7 |
| 0.1-0.25% | 30,194 | 29.2 | 51.4 | +0.3 | 0.3 | 48.9 | -0.0 | 0.4 | +0.1 | 0.8 |
| 0.25-0.5% | 29,809 | 28.8 | 52.6 | +1.5 | 2.2 | 50.3 | +1.4 | 1.9 | +1.5 | 3.2 |
| 0.5-1% | 16,676 | 16.1 | 53.3 | +2.3 | 1.8 | 51.6 | +2.7 | 2.3 | +2.5 | 2.6 |
| 1-2% | 2,768 | 2.7 | 52.4 | +1.3 | 0.3 | 51.2 | +2.3 | 0.3 | +1.8 | -0.1 |
| 2% or more | 149 | 0.1 | 54.5 | +3.5 | 1.0 | 52.8 | +3.9 | 0.9 | +3.7 | 1.3 |

**Group 3**

| size | rows | share of rows % | beat the group over 2 days: tomorrow up % | lift | t | lagged it: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.05% | 14,235 | 10.4 | 50.8 | -0.1 | 0.1 | 47.9 | -1.1 | -0.8 | -0.6 | -0.8 |
| 0.05-0.1% | 14,074 | 10.2 | 51.6 | +0.7 | 1.8 | 49.3 | +0.2 | 0.9 | +0.4 | 1.8 |
| 0.1-0.25% | 38,009 | 27.7 | 51.1 | +0.2 | 1.0 | 50.2 | +1.2 | 1.8 | +0.7 | 2.4 |
| 0.25-0.5% | 40,636 | 29.6 | 51.7 | +0.8 | 1.1 | 49.7 | +0.6 | 1.2 | +0.7 | 1.7 |
| 0.5-1% | 25,170 | 18.3 | 52.6 | +1.6 | 2.3 | 50.5 | +1.5 | 1.8 | +1.6 | 2.4 |
| 1-2% | 4,844 | 3.5 | 53.8 | +2.9 | 1.1 | 51.7 | +2.6 | 0.5 | +2.8 | 0.4 |
| 2% or more | 375 | 0.3 | 62.9 | +11.9 | 1.9 | 54.5 | +5.4 | 1.8 | +8.5 | 2.5 |

**Group 4**

| size | rows | share of rows % | beat the group over 2 days: tomorrow up % | lift | t | lagged it: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.05% | 14,081 | 15.0 | 52.6 | +1.7 | 2.2 | 49.2 | +0.1 | 1.2 | +0.9 | 2.2 |
| 0.05-0.1% | 13,348 | 14.2 | 51.8 | +0.9 | 0.3 | 49.4 | +0.3 | 0.0 | +0.6 | 0.7 |
| 0.1-0.25% | 31,769 | 33.9 | 50.9 | -0.0 | 0.3 | 49.9 | +0.8 | 2.0 | +0.4 | 0.8 |
| 0.25-0.5% | 24,535 | 26.2 | 52.3 | +1.4 | 2.2 | 51.0 | +1.9 | 2.1 | +1.7 | 3.0 |
| 0.5-1% | 9,012 | 9.6 | 53.0 | +2.1 | 1.3 | 49.7 | +0.6 | 0.6 | +1.3 | 1.3 |
| 1-2% | 918 | 1.0 | 59.6 | +8.7 | 3.8 | 58.1 | +9.0 | 2.8 | +8.9 | 4.3 |
| 2% or more | 29 | 0.0 | 22.2 | -28.7 | -1.2 | 60.0 | +10.9 | 0.6 | -1.4 | -0.2 |

**All groups**

| size | rows | share of rows % | beat the group over 2 days: tomorrow up % | lift | t | lagged it: tomorrow not up % | lift | t | both: lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| < 0.05% | 51,151 | 12.7 | 51.3 | +0.5 | 0.7 | 49.0 | -0.2 | 0.3 | +0.1 | 0.9 |
| 0.05-0.1% | 49,050 | 12.2 | 51.4 | +0.6 | 1.6 | 49.4 | +0.2 | 1.8 | +0.4 | 2.2 |
| 0.1-0.25% | 123,370 | 30.6 | 51.0 | +0.2 | 0.8 | 49.7 | +0.5 | 2.7 | +0.3 | 2.6 |
| 0.25-0.5% | 111,891 | 27.8 | 52.1 | +1.3 | 3.4 | 50.4 | +1.2 | 4.4 | +1.3 | 5.6 |
| 0.5-1% | 57,486 | 14.3 | 52.7 | +1.8 | 3.8 | 51.0 | +1.9 | 4.2 | +1.9 | 5.3 |
| 1-2% | 9,620 | 2.4 | 53.3 | +2.4 | 2.1 | 52.4 | +3.3 | 0.9 | +2.8 | 1.4 |
| 2% or more | 635 | 0.2 | 57.3 | +6.5 | 1.6 | 54.0 | +4.9 | 1.7 | +5.6 | 2.2 |

## 3. Today against yesterday: the strategy's own moves

Rows where today's move went the other way from yesterday's, by how much of yesterday's move today took back. Each cell: the share of rows where tomorrow went yesterday's way. Positive lift: the trend (yesterday, and the 2-day call where it differs) wins. Negative lift: today's call wins.

**All groups**, all dev, by yesterday's size

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 207,369 | 51.4 | 51.6 | 50.0 | +1.6 | 7.2 |
| all sizes | took back under 25% | 32,463 | 8.1 | 48.7 | 50.0 | -1.3 | -2.9 |
| all sizes | took back 25-50% | 27,864 | 6.9 | 48.4 | 50.0 | -1.6 | -3.6 |
| all sizes | took back 50-100% | 39,500 | 9.8 | 47.8 | 50.0 | -2.2 | -7.3 |
| all sizes | took back 100-200% | 38,177 | 9.5 | 47.2 | 50.0 | -2.7 | -8.4 |
| all sizes | took back 200% or more | 57,830 | 14.3 | 46.8 | 50.0 | -3.2 | -9.9 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 99,827 | 24.8 | 48.2 | 50.0 | -1.8 | -6.9 |
| all sizes | took back 100% or more | 96,007 | 23.8 | 47.0 | 50.0 | -3.0 | -11.3 |
| < 0.1% | went the same way as yesterday | 69,886 | 17.3 | 52.0 | 50.0 | +1.9 | 9.1 |
| < 0.1% | took back under 25% | 3,666 | 0.9 | 50.5 | 50.0 | +0.5 | 1.5 |
| < 0.1% | took back 25-50% | 3,658 | 0.9 | 49.0 | 50.0 | -1.0 | -1.6 |
| < 0.1% | took back 50-100% | 6,790 | 1.7 | 49.4 | 50.0 | -0.6 | -1.4 |
| < 0.1% | took back 100-200% | 11,262 | 2.8 | 49.2 | 50.0 | -0.8 | -1.7 |
| < 0.1% | took back 200% or more | 43,584 | 10.8 | 47.2 | 50.0 | -2.7 | -8.0 |
| < 0.1% | took back under 100% (the 2-day call differs from today's) | 14,114 | 3.5 | 49.6 | 50.0 | -0.4 | 0.0 |
| < 0.1% | took back 100% or more | 54,846 | 13.6 | 47.6 | 50.0 | -2.3 | -7.8 |
| 0.1-0.25% | went the same way as yesterday | 71,862 | 17.8 | 51.6 | 50.0 | +1.6 | 6.3 |
| 0.1-0.25% | took back under 25% | 11,126 | 2.8 | 49.1 | 50.0 | -0.9 | -0.3 |
| 0.1-0.25% | took back 25-50% | 10,171 | 2.5 | 49.1 | 50.0 | -1.0 | -1.7 |
| 0.1-0.25% | took back 50-100% | 16,603 | 4.1 | 48.3 | 50.0 | -1.7 | -4.3 |
| 0.1-0.25% | took back 100-200% | 18,307 | 4.5 | 47.1 | 50.0 | -2.9 | -6.8 |
| 0.1-0.25% | took back 200% or more | 12,345 | 3.1 | 45.8 | 50.0 | -4.2 | -7.9 |
| 0.1-0.25% | took back under 100% (the 2-day call differs from today's) | 37,900 | 9.4 | 48.7 | 50.0 | -1.3 | -3.4 |
| 0.1-0.25% | took back 100% or more | 30,652 | 7.6 | 46.6 | 50.0 | -3.4 | -9.8 |
| 0.25-0.5% | went the same way as yesterday | 47,136 | 11.7 | 51.4 | 50.1 | +1.3 | 3.8 |
| 0.25-0.5% | took back under 25% | 11,589 | 2.9 | 48.5 | 50.0 | -1.6 | -2.0 |
| 0.25-0.5% | took back 25-50% | 9,642 | 2.4 | 48.3 | 50.0 | -1.7 | -3.2 |
| 0.25-0.5% | took back 50-100% | 12,150 | 3.0 | 46.6 | 50.0 | -3.4 | -5.9 |
| 0.25-0.5% | took back 100-200% | 7,287 | 1.8 | 45.1 | 50.0 | -4.9 | -6.3 |
| 0.25-0.5% | took back 200% or more | 1,747 | 0.4 | 44.7 | 50.0 | -5.3 | -4.3 |
| 0.25-0.5% | took back under 100% (the 2-day call differs from today's) | 33,381 | 8.3 | 47.7 | 50.0 | -2.3 | -6.0 |
| 0.25-0.5% | took back 100% or more | 9,034 | 2.2 | 45.0 | 50.0 | -5.0 | -6.4 |
| 0.5-1% | went the same way as yesterday | 16,294 | 4.0 | 50.8 | 50.1 | +0.7 | 0.2 |
| 0.5-1% | took back under 25% | 5,241 | 1.3 | 47.3 | 50.0 | -2.7 | -1.8 |
| 0.5-1% | took back 25-50% | 3,815 | 0.9 | 46.3 | 50.0 | -3.7 | -3.3 |
| 0.5-1% | took back 50-100% | 3,580 | 0.9 | 46.1 | 50.0 | -3.8 | -3.6 |
| 0.5-1% | took back 100-200% | 1,233 | 0.3 | 44.2 | 50.0 | -5.8 | -2.3 |
| 0.5-1% | took back 200% or more | 151 | 0.0 | 41.7 | 50.0 | -8.3 | -2.2 |
| 0.5-1% | took back under 100% (the 2-day call differs from today's) | 12,636 | 3.1 | 46.7 | 50.0 | -3.3 | -3.4 |
| 0.5-1% | took back 100% or more | 1,384 | 0.3 | 43.9 | 50.0 | -6.0 | -2.6 |
| 1% or more | went the same way as yesterday | 2,191 | 0.5 | 50.5 | 50.1 | +0.4 | -0.4 |
| 1% or more | took back under 25% | 841 | 0.2 | 48.6 | 49.9 | -1.3 | -1.0 |
| 1% or more | took back 25-50% | 578 | 0.1 | 47.9 | 49.9 | -2.0 | -0.9 |
| 1% or more | took back 50-100% | 377 | 0.1 | 48.5 | 49.9 | -1.4 | -0.1 |
| 1% or more | took back 100-200% | 88 | - | - | - | - | - |
| 1% or more | took back 200% or more | 3 | - | - | - | - | - |
| 1% or more | took back under 100% (the 2-day call differs from today's) | 1,796 | 0.4 | 48.4 | 49.9 | -1.5 | -1.4 |
| 1% or more | took back 100% or more | 91 | - | - | - | - | - |

**All groups**, all sizes, by third

| today's move | all dev: rows | yesterday's way % | lift | t | third 1: rows | yesterday's way % | lift | t | third 2: rows | yesterday's way % | lift | t | third 3: rows | yesterday's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| went the same way as yesterday | 207,369 | 51.6 | +1.6 | 7.2 | 35,269 | 54.1 | +3.9 | 6.2 | 81,465 | 51.0 | +1.0 | 2.8 | 90,635 | 51.2 | +1.1 | 2.8 |
| took back under 25% | 32,463 | 48.7 | -1.3 | -2.9 | 5,114 | 49.0 | -1.2 | -1.2 | 12,777 | 47.4 | -2.6 | -4.6 | 14,572 | 49.8 | -0.3 | 0.3 |
| took back 25-50% | 27,864 | 48.4 | -1.6 | -3.6 | 4,513 | 47.3 | -2.8 | -2.0 | 10,945 | 47.5 | -2.5 | -4.1 | 12,406 | 49.5 | -0.5 | -0.5 |
| took back 50-100% | 39,500 | 47.8 | -2.2 | -7.3 | 6,304 | 44.8 | -5.2 | -5.8 | 15,527 | 48.0 | -2.0 | -3.9 | 17,669 | 48.6 | -1.4 | -2.6 |
| took back 100-200% | 38,177 | 47.2 | -2.7 | -8.4 | 6,104 | 43.9 | -6.1 | -6.5 | 14,992 | 47.2 | -2.8 | -4.9 | 17,081 | 48.5 | -1.5 | -2.8 |
| took back 200% or more | 57,830 | 46.8 | -3.2 | -9.9 | 9,301 | 44.1 | -5.8 | -6.6 | 22,766 | 46.7 | -3.3 | -7.3 | 25,763 | 47.9 | -2.1 | -3.5 |
| took back under 100% (the 2-day call differs from today's) | 99,827 | 48.2 | -1.8 | -6.9 | 15,931 | 46.9 | -3.2 | -4.9 | 39,249 | 47.7 | -2.3 | -5.7 | 44,647 | 49.3 | -0.7 | -1.5 |
| took back 100% or more | 96,007 | 47.0 | -3.0 | -11.3 | 15,405 | 44.0 | -5.9 | -8.2 | 37,758 | 46.9 | -3.1 | -7.6 | 42,844 | 48.2 | -1.8 | -3.7 |

**Group 1**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 35,600 | 51.7 | 52.1 | 50.0 | +2.1 | 3.4 |
| all sizes | took back under 25% | 5,607 | 8.1 | 50.2 | 50.0 | +0.2 | 0.5 |
| all sizes | took back 25-50% | 4,780 | 6.9 | 48.6 | 50.0 | -1.4 | -1.3 |
| all sizes | took back 50-100% | 6,746 | 9.8 | 48.0 | 50.0 | -2.0 | -3.0 |
| all sizes | took back 100-200% | 6,545 | 9.5 | 46.8 | 50.0 | -3.2 | -2.7 |
| all sizes | took back 200% or more | 9,532 | 13.9 | 47.2 | 50.0 | -2.8 | -2.5 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 17,133 | 24.9 | 48.9 | 50.0 | -1.1 | -2.0 |
| all sizes | took back 100% or more | 16,077 | 23.4 | 47.1 | 50.0 | -2.9 | -3.3 |

**Group 2**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 53,133 | 51.4 | 51.2 | 50.1 | +1.1 | 2.3 |
| all sizes | took back under 25% | 8,250 | 8.0 | 47.7 | 50.0 | -2.3 | -2.5 |
| all sizes | took back 25-50% | 7,027 | 6.8 | 47.7 | 50.0 | -2.3 | -3.4 |
| all sizes | took back 50-100% | 10,065 | 9.7 | 48.3 | 50.0 | -1.7 | -2.3 |
| all sizes | took back 100-200% | 9,856 | 9.5 | 47.1 | 50.0 | -2.9 | -4.2 |
| all sizes | took back 200% or more | 15,027 | 14.5 | 45.6 | 49.9 | -4.4 | -5.6 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 25,342 | 24.5 | 47.9 | 50.0 | -2.1 | -3.8 |
| all sizes | took back 100% or more | 24,883 | 24.1 | 46.2 | 50.0 | -3.8 | -6.0 |

**Group 3**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 70,081 | 51.0 | 51.4 | 50.0 | +1.4 | 3.1 |
| all sizes | took back under 25% | 10,882 | 7.9 | 48.8 | 50.0 | -1.2 | -2.6 |
| all sizes | took back 25-50% | 9,670 | 7.0 | 48.5 | 50.0 | -1.5 | -2.3 |
| all sizes | took back 50-100% | 13,596 | 9.9 | 46.9 | 50.0 | -3.1 | -5.6 |
| all sizes | took back 100-200% | 13,216 | 9.6 | 47.2 | 50.0 | -2.8 | -4.6 |
| all sizes | took back 200% or more | 19,898 | 14.5 | 47.3 | 50.0 | -2.7 | -5.6 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 34,148 | 24.9 | 48.0 | 50.0 | -2.0 | -5.1 |
| all sizes | took back 100% or more | 33,114 | 24.1 | 47.3 | 50.0 | -2.7 | -6.5 |

**Group 4**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 48,555 | 51.8 | 52.0 | 50.0 | +1.9 | 4.1 |
| all sizes | took back under 25% | 7,724 | 8.2 | 48.6 | 50.0 | -1.4 | -0.9 |
| all sizes | took back 25-50% | 6,387 | 6.8 | 48.8 | 50.0 | -1.2 | -1.9 |
| all sizes | took back 50-100% | 9,093 | 9.7 | 48.3 | 50.0 | -1.7 | -3.8 |
| all sizes | took back 100-200% | 8,560 | 9.1 | 47.9 | 50.0 | -2.1 | -3.4 |
| all sizes | took back 200% or more | 13,373 | 14.3 | 47.2 | 50.0 | -2.8 | -4.3 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 23,204 | 24.8 | 48.6 | 50.0 | -1.5 | -3.2 |
| all sizes | took back 100% or more | 21,933 | 23.4 | 47.4 | 50.0 | -2.5 | -4.8 |

## 3. Today against yesterday: moves relative to the group

Rows where today's move went the other way from yesterday's, by how much of yesterday's move today took back. Each cell: the share of rows where tomorrow went yesterday's way. Positive lift: the trend (yesterday, and the 2-day call where it differs) wins. Negative lift: today's call wins.

**All groups**, all dev, by yesterday's size

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 207,035 | 51.3 | 51.2 | 50.0 | +1.2 | 6.6 |
| all sizes | took back under 25% | 32,456 | 8.0 | 49.4 | 50.0 | -0.6 | -1.9 |
| all sizes | took back 25-50% | 27,870 | 6.9 | 47.9 | 50.0 | -2.1 | -4.7 |
| all sizes | took back 50-100% | 39,811 | 9.9 | 48.1 | 50.0 | -1.9 | -5.7 |
| all sizes | took back 100-200% | 38,342 | 9.5 | 47.3 | 50.0 | -2.8 | -7.9 |
| all sizes | took back 200% or more | 57,689 | 14.3 | 47.4 | 50.0 | -2.6 | -10.4 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 100,137 | 24.8 | 48.5 | 50.0 | -1.5 | -6.0 |
| all sizes | took back 100% or more | 96,031 | 23.8 | 47.4 | 50.0 | -2.7 | -11.2 |
| < 0.1% | went the same way as yesterday | 71,042 | 17.6 | 51.3 | 50.0 | +1.3 | 6.3 |
| < 0.1% | took back under 25% | 3,669 | 0.9 | 50.9 | 50.0 | +1.0 | 0.1 |
| < 0.1% | took back 25-50% | 3,557 | 0.9 | 48.6 | 50.0 | -1.4 | -1.6 |
| < 0.1% | took back 50-100% | 6,846 | 1.7 | 49.4 | 50.0 | -0.6 | -1.1 |
| < 0.1% | took back 100-200% | 11,678 | 2.9 | 49.0 | 50.0 | -1.0 | -0.9 |
| < 0.1% | took back 200% or more | 44,204 | 11.0 | 47.9 | 50.0 | -2.1 | -8.3 |
| < 0.1% | took back under 100% (the 2-day call differs from today's) | 14,072 | 3.5 | 49.6 | 50.0 | -0.4 | -0.9 |
| < 0.1% | took back 100% or more | 55,882 | 13.9 | 48.1 | 50.0 | -1.9 | -7.9 |
| 0.1-0.25% | went the same way as yesterday | 73,742 | 18.3 | 51.4 | 50.0 | +1.4 | 6.2 |
| 0.1-0.25% | took back under 25% | 11,518 | 2.9 | 49.0 | 50.0 | -1.0 | -1.0 |
| 0.1-0.25% | took back 25-50% | 10,574 | 2.6 | 48.3 | 50.0 | -1.7 | -2.4 |
| 0.1-0.25% | took back 50-100% | 17,463 | 4.3 | 48.6 | 50.0 | -1.4 | -3.3 |
| 0.1-0.25% | took back 100-200% | 18,910 | 4.7 | 47.0 | 50.0 | -3.0 | -6.9 |
| 0.1-0.25% | took back 200% or more | 12,055 | 3.0 | 46.3 | 50.0 | -3.7 | -6.7 |
| 0.1-0.25% | took back under 100% (the 2-day call differs from today's) | 39,555 | 9.8 | 48.6 | 50.0 | -1.3 | -3.3 |
| 0.1-0.25% | took back 100% or more | 30,965 | 7.7 | 46.7 | 50.0 | -3.3 | -9.1 |
| 0.25-0.5% | went the same way as yesterday | 47,083 | 11.7 | 51.0 | 50.0 | +1.0 | 3.4 |
| 0.25-0.5% | took back under 25% | 12,028 | 3.0 | 49.7 | 50.0 | -0.3 | -1.4 |
| 0.25-0.5% | took back 25-50% | 10,112 | 2.5 | 47.9 | 50.0 | -2.1 | -2.6 |
| 0.25-0.5% | took back 50-100% | 12,360 | 3.1 | 47.3 | 50.0 | -2.8 | -4.3 |
| 0.25-0.5% | took back 100-200% | 6,766 | 1.7 | 45.4 | 50.0 | -4.6 | -5.2 |
| 0.25-0.5% | took back 200% or more | 1,339 | 0.3 | 44.1 | 50.0 | -6.0 | -4.4 |
| 0.25-0.5% | took back under 100% (the 2-day call differs from today's) | 34,500 | 8.6 | 48.3 | 50.0 | -1.7 | -4.3 |
| 0.25-0.5% | took back 100% or more | 8,105 | 2.0 | 45.2 | 50.0 | -4.8 | -6.4 |
| 0.5-1% | went the same way as yesterday | 13,840 | 3.4 | 50.3 | 50.0 | +0.3 | -0.7 |
| 0.5-1% | took back under 25% | 4,706 | 1.2 | 48.0 | 50.0 | -2.0 | -3.4 |
| 0.5-1% | took back 25-50% | 3,275 | 0.8 | 45.8 | 50.0 | -4.2 | -2.7 |
| 0.5-1% | took back 50-100% | 2,927 | 0.7 | 45.8 | 50.0 | -4.2 | -2.5 |
| 0.5-1% | took back 100-200% | 936 | 0.2 | 41.9 | 50.0 | -8.2 | -2.7 |
| 0.5-1% | took back 200% or more | 88 | - | - | - | - | - |
| 0.5-1% | took back under 100% (the 2-day call differs from today's) | 10,908 | 2.7 | 46.7 | 50.0 | -3.3 | -3.8 |
| 0.5-1% | took back 100% or more | 1,024 | 0.3 | 41.5 | 50.1 | -8.5 | -3.0 |
| 1% or more | went the same way as yesterday | 1,328 | 0.3 | 50.8 | 50.0 | +0.9 | 0.5 |
| 1% or more | took back under 25% | 535 | 0.1 | 49.7 | 49.9 | -0.2 | -0.1 |
| 1% or more | took back 25-50% | 352 | 0.1 | 48.0 | 50.0 | -1.9 | -0.7 |
| 1% or more | took back 50-100% | 215 | 0.1 | 47.9 | 50.0 | -2.0 | 0.1 |
| 1% or more | took back 100-200% | 52 | - | - | - | - | - |
| 1% or more | took back 200% or more | 3 | - | - | - | - | - |
| 1% or more | took back under 100% (the 2-day call differs from today's) | 1,102 | 0.3 | 48.8 | 50.0 | -1.1 | -0.5 |
| 1% or more | took back 100% or more | 55 | - | - | - | - | - |

**All groups**, all sizes, by third

| today's move | all dev: rows | yesterday's way % | lift | t | third 1: rows | yesterday's way % | lift | t | third 2: rows | yesterday's way % | lift | t | third 3: rows | yesterday's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| went the same way as yesterday | 207,035 | 51.2 | +1.2 | 6.6 | 35,157 | 53.4 | +3.4 | 6.1 | 81,515 | 50.9 | +0.9 | 2.6 | 90,363 | 50.6 | +0.6 | 1.9 |
| took back under 25% | 32,456 | 49.4 | -0.6 | -1.9 | 5,126 | 48.6 | -1.4 | -1.0 | 12,894 | 48.7 | -1.3 | -2.6 | 14,436 | 50.2 | +0.3 | 0.2 |
| took back 25-50% | 27,870 | 47.9 | -2.1 | -4.7 | 4,398 | 47.4 | -2.5 | -2.1 | 10,881 | 47.1 | -2.9 | -4.8 | 12,591 | 48.7 | -1.3 | -1.8 |
| took back 50-100% | 39,811 | 48.1 | -1.9 | -5.7 | 6,274 | 46.1 | -3.9 | -4.0 | 15,630 | 47.6 | -2.4 | -4.8 | 17,907 | 49.3 | -0.7 | -1.1 |
| took back 100-200% | 38,342 | 47.3 | -2.8 | -7.9 | 6,267 | 45.2 | -4.9 | -5.0 | 15,039 | 46.4 | -3.6 | -6.8 | 17,036 | 48.8 | -1.2 | -2.3 |
| took back 200% or more | 57,689 | 47.4 | -2.6 | -10.4 | 9,383 | 43.8 | -6.2 | -8.3 | 22,513 | 47.0 | -3.0 | -7.3 | 25,793 | 49.1 | -0.9 | -1.8 |
| took back under 100% (the 2-day call differs from today's) | 100,137 | 48.5 | -1.5 | -6.0 | 15,798 | 47.3 | -2.7 | -3.8 | 39,405 | 47.8 | -2.2 | -5.6 | 44,934 | 49.4 | -0.5 | -1.2 |
| took back 100% or more | 96,031 | 47.4 | -2.7 | -11.2 | 15,650 | 44.3 | -5.7 | -8.2 | 37,552 | 46.8 | -3.2 | -8.6 | 42,829 | 49.0 | -1.0 | -2.5 |

**Group 1**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 35,363 | 51.4 | 50.9 | 50.0 | +0.9 | 2.0 |
| all sizes | took back under 25% | 5,752 | 8.4 | 49.3 | 50.0 | -0.7 | -1.3 |
| all sizes | took back 25-50% | 4,769 | 6.9 | 48.7 | 50.0 | -1.3 | -1.3 |
| all sizes | took back 50-100% | 6,810 | 9.9 | 48.9 | 50.0 | -1.1 | -0.8 |
| all sizes | took back 100-200% | 6,560 | 9.5 | 48.5 | 50.0 | -1.5 | -1.5 |
| all sizes | took back 200% or more | 9,556 | 13.9 | 48.7 | 50.0 | -1.3 | -0.6 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 17,331 | 25.2 | 49.0 | 50.0 | -1.0 | -1.4 |
| all sizes | took back 100% or more | 16,116 | 23.4 | 48.6 | 50.0 | -1.4 | -1.4 |

**Group 2**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 53,187 | 51.5 | 51.1 | 50.0 | +1.1 | 2.4 |
| all sizes | took back under 25% | 8,104 | 7.8 | 49.8 | 50.0 | -0.2 | 0.4 |
| all sizes | took back 25-50% | 7,050 | 6.8 | 47.8 | 50.0 | -2.2 | -2.8 |
| all sizes | took back 50-100% | 10,097 | 9.8 | 48.2 | 50.0 | -1.8 | -2.7 |
| all sizes | took back 100-200% | 9,916 | 9.6 | 47.4 | 50.0 | -2.7 | -4.1 |
| all sizes | took back 200% or more | 15,004 | 14.5 | 45.9 | 50.0 | -4.1 | -6.2 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 25,251 | 24.4 | 48.6 | 50.0 | -1.4 | -2.6 |
| all sizes | took back 100% or more | 24,920 | 24.1 | 46.5 | 50.0 | -3.5 | -6.7 |

**Group 3**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 70,081 | 51.0 | 51.2 | 50.0 | +1.2 | 3.4 |
| all sizes | took back under 25% | 10,910 | 7.9 | 49.4 | 50.0 | -0.6 | -1.0 |
| all sizes | took back 25-50% | 9,606 | 7.0 | 47.6 | 50.0 | -2.4 | -4.4 |
| all sizes | took back 50-100% | 13,749 | 10.0 | 47.2 | 50.0 | -2.8 | -4.2 |
| all sizes | took back 100-200% | 13,086 | 9.5 | 46.8 | 50.0 | -3.2 | -5.5 |
| all sizes | took back 200% or more | 19,911 | 14.5 | 47.6 | 50.0 | -2.4 | -5.3 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 34,265 | 24.9 | 48.0 | 50.0 | -2.0 | -4.7 |
| all sizes | took back 100% or more | 32,997 | 24.0 | 47.3 | 50.0 | -2.7 | -6.5 |

**Group 4**, all dev, all sizes

| yesterday's move | today's move | rows | share of rows % | tomorrow went yesterday's way % | line % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | went the same way as yesterday | 48,404 | 51.7 | 51.5 | 50.0 | +1.5 | 3.7 |
| all sizes | took back under 25% | 7,690 | 8.2 | 48.9 | 50.0 | -1.1 | -1.1 |
| all sizes | took back 25-50% | 6,445 | 6.9 | 47.7 | 50.0 | -2.3 | -4.1 |
| all sizes | took back 50-100% | 9,155 | 9.8 | 48.7 | 50.0 | -1.3 | -1.6 |
| all sizes | took back 100-200% | 8,780 | 9.4 | 46.9 | 50.0 | -3.1 | -4.2 |
| all sizes | took back 200% or more | 13,218 | 14.1 | 47.9 | 50.0 | -2.1 | -4.0 |
| all sizes | took back under 100% (the 2-day call differs from today's) | 23,290 | 24.9 | 48.5 | 50.0 | -1.5 | -2.7 |
| all sizes | took back 100% or more | 21,998 | 23.5 | 47.5 | 50.0 | -2.5 | -5.1 |

## 4. Yesterday, at the same size of today's move: the strategy's own moves

Today's call, sign(RET_1) (or the sign of today's relative move), by size of today's move: on rows where yesterday went the same way, and where it went the other way. Each cell: the share of rows where tomorrow went today's way.

**Group 1**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 35,600 | 52.1 | +2.1 | 3.4 | 33,210 | 52.0 | +2.0 | 3.3 | 23,613 | 52.9 | +2.9 | 3.5 | 21,747 | 51.9 | +1.9 | 2.5 |
| < 0.1% | 14,413 | 50.8 | +0.8 | 1.2 | 14,115 | 50.2 | +0.2 | 0.5 | 8,627 | 51.4 | +1.4 | 1.7 | 8,308 | 49.3 | -0.7 | -0.1 |
| 0.1-0.25% | 12,824 | 52.3 | +2.3 | 2.6 | 11,967 | 52.1 | +2.1 | 3.3 | 8,341 | 53.0 | +3.0 | 2.5 | 7,805 | 52.0 | +2.0 | 2.5 |
| 0.25-0.5% | 6,212 | 54.9 | +4.9 | 3.0 | 5,483 | 54.0 | +4.0 | 3.0 | 4,770 | 56.0 | +6.0 | 3.3 | 4,212 | 54.1 | +4.1 | 2.8 |
| 0.5-1% | 1,861 | 53.3 | +3.3 | 1.1 | 1,435 | 58.5 | +8.5 | 1.5 | 1,632 | 53.6 | +3.6 | 0.9 | 1,233 | 59.1 | +9.1 | 1.2 |
| 1-2% | 263 | 43.7 | -6.3 | -1.3 | 198 | 71.2 | +21.2 | 1.8 | 219 | 41.6 | -8.4 | -1.2 | 179 | 70.4 | +20.4 | 1.4 |
| 2-5% | 27 | - | - | - | 12 | - | - | - | 24 | - | - | - | 10 | - | - | - |
| 5% or more | 0 | - | - | - | 0 | - | - | - | 0 | - | - | - | 0 | - | - | - |

**Group 2**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 53,133 | 51.2 | +1.1 | 2.3 | 50,225 | 52.9 | +2.9 | 6.4 | 22,966 | 50.3 | +0.2 | 0.2 | 22,254 | 51.6 | +1.6 | 1.9 |
| < 0.1% | 16,870 | 49.4 | -0.6 | -0.8 | 16,758 | 51.7 | +1.7 | 3.0 | 7,857 | 48.7 | -1.4 | -2.2 | 7,891 | 51.1 | +1.1 | 1.2 |
| 0.1-0.25% | 18,447 | 50.9 | +0.8 | 1.2 | 17,779 | 52.0 | +1.9 | 2.9 | 8,199 | 50.3 | +0.2 | 0.0 | 8,091 | 50.2 | +0.1 | 0.0 |
| 0.25-0.5% | 12,633 | 52.7 | +2.6 | 3.7 | 11,541 | 54.3 | +4.2 | 4.8 | 5,082 | 51.1 | +0.9 | 0.9 | 4,836 | 53.3 | +3.2 | 2.2 |
| 0.5-1% | 4,564 | 54.7 | +4.6 | 2.6 | 3,701 | 58.1 | +8.1 | 5.3 | 1,620 | 55.8 | +5.6 | 1.6 | 1,329 | 57.8 | +7.8 | 2.5 |
| 1-2% | 594 | 49.3 | -0.8 | 0.2 | 421 | 59.6 | +9.7 | 3.3 | 189 | 51.3 | +1.2 | 0.5 | 102 | 56.9 | +7.0 | 0.7 |
| 2-5% | 25 | - | - | - | 24 | - | - | - | 19 | - | - | - | 4 | - | - | - |
| 5% or more | 0 | - | - | - | 1 | - | - | - | 0 | - | - | - | 1 | - | - | - |

**Group 3**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 70,081 | 51.4 | +1.4 | 3.1 | 67,262 | 52.4 | +2.4 | 6.9 | 22,405 | 49.4 | -0.6 | -1.2 | 23,165 | 49.7 | -0.3 | -0.6 |
| < 0.1% | 19,960 | 49.5 | -0.5 | -0.8 | 20,055 | 50.9 | +0.9 | 2.5 | 6,940 | 48.9 | -1.1 | -0.9 | 7,144 | 49.5 | -0.5 | -0.2 |
| 0.1-0.25% | 23,617 | 50.6 | +0.5 | 1.5 | 22,843 | 52.1 | +2.1 | 4.4 | 7,840 | 49.7 | -0.3 | -0.2 | 7,955 | 49.4 | -0.6 | -0.8 |
| 0.25-0.5% | 18,275 | 52.7 | +2.7 | 4.5 | 17,292 | 53.8 | +3.7 | 5.7 | 5,502 | 49.4 | -0.6 | -0.7 | 5,885 | 50.6 | +0.6 | -0.3 |
| 0.5-1% | 7,136 | 55.0 | +4.9 | 3.3 | 6,171 | 54.1 | +4.1 | 4.9 | 1,846 | 49.4 | -0.6 | -0.5 | 1,935 | 48.0 | -1.9 | -0.0 |
| 1-2% | 974 | 57.6 | +7.5 | 3.1 | 833 | 55.3 | +5.4 | 2.4 | 254 | 56.3 | +6.4 | 0.4 | 231 | 56.3 | +6.4 | 1.1 |
| 2-5% | 118 | 62.7 | +12.4 | 0.9 | 68 | - | - | - | 23 | - | - | - | 15 | - | - | - |
| 5% or more | 1 | - | - | - | 0 | - | - | - | 0 | - | - | - | 0 | - | - | - |

**Group 4**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 48,555 | 52.0 | +1.9 | 4.1 | 45,137 | 52.0 | +2.0 | 4.2 | 21,651 | 52.0 | +1.9 | 2.7 | 20,325 | 52.0 | +2.0 | 2.7 |
| < 0.1% | 19,832 | 50.8 | +0.8 | 1.3 | 19,315 | 51.3 | +1.4 | 3.1 | 9,519 | 50.9 | +0.9 | 1.3 | 9,356 | 51.3 | +1.3 | 2.4 |
| 0.1-0.25% | 17,337 | 51.8 | +1.8 | 3.3 | 16,309 | 52.4 | +2.4 | 4.0 | 7,972 | 51.7 | +1.6 | 1.9 | 7,477 | 52.4 | +2.4 | 2.2 |
| 0.25-0.5% | 8,833 | 54.0 | +4.0 | 3.5 | 7,631 | 53.0 | +3.0 | 4.0 | 3,459 | 54.8 | +4.7 | 2.9 | 2,972 | 53.8 | +3.7 | 2.5 |
| 0.5-1% | 2,360 | 55.2 | +5.1 | 2.1 | 1,777 | 50.9 | +0.9 | 1.9 | 683 | 55.5 | +5.4 | 1.6 | 506 | 50.8 | +0.8 | 1.8 |
| 1-2% | 187 | 52.9 | +2.7 | 0.3 | 103 | 45.6 | -4.5 | 0.3 | 18 | - | - | - | 14 | - | - | - |
| 2-5% | 6 | - | - | - | 2 | - | - | - | 0 | - | - | - | 0 | - | - | - |
| 5% or more | 0 | - | - | - | 0 | - | - | - | 0 | - | - | - | 0 | - | - | - |

**All groups**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 207,369 | 51.6 | +1.6 | 7.2 | 195,834 | 52.4 | +2.4 | 11.0 | 90,635 | 51.2 | +1.1 | 2.8 | 87,491 | 51.3 | +1.3 | 3.2 |
| < 0.1% | 71,075 | 50.1 | +0.1 | 0.7 | 70,243 | 51.1 | +1.1 | 3.7 | 32,943 | 50.1 | +0.1 | 0.3 | 32,699 | 50.3 | +0.4 | 0.4 |
| 0.1-0.25% | 72,225 | 51.3 | +1.2 | 5.1 | 68,898 | 52.1 | +2.1 | 7.7 | 32,352 | 51.2 | +1.1 | 2.4 | 31,328 | 50.9 | +0.9 | 1.9 |
| 0.25-0.5% | 45,953 | 53.3 | +3.2 | 8.4 | 41,947 | 53.8 | +3.8 | 9.5 | 18,813 | 52.5 | +2.4 | 3.2 | 17,905 | 52.7 | +2.6 | 3.5 |
| 0.5-1% | 15,921 | 54.7 | +4.7 | 5.0 | 13,084 | 55.3 | +5.3 | 6.8 | 5,781 | 53.1 | +3.0 | 1.7 | 5,003 | 53.6 | +3.6 | 1.9 |
| 1-2% | 2,018 | 52.9 | +2.8 | 1.8 | 1,555 | 57.9 | +7.9 | 3.6 | 680 | 50.6 | +0.6 | -0.2 | 526 | 61.0 | +11.1 | 1.6 |
| 2-5% | 176 | 55.7 | +5.4 | 0.1 | 106 | 50.0 | -0.2 | 0.9 | 66 | - | - | - | 29 | - | - | - |
| 5% or more | 1 | - | - | - | 1 | - | - | - | 0 | - | - | - | 1 | - | - | - |

## 4. Yesterday, at the same size of today's move: moves relative to the group

Today's call, sign(RET_1) (or the sign of today's relative move), by size of today's move: on rows where yesterday went the same way, and where it went the other way. Each cell: the share of rows where tomorrow went today's way.

**Group 1**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 35,363 | 50.9 | +0.9 | 2.0 | 33,447 | 51.2 | +1.2 | 2.2 | 23,473 | 51.2 | +1.2 | 1.8 | 21,887 | 50.8 | +0.8 | 1.3 |
| < 0.05% | 7,736 | 49.5 | -0.5 | -0.5 | 7,885 | 50.9 | +0.9 | 1.7 | 4,586 | 49.5 | -0.5 | -0.4 | 4,678 | 50.7 | +0.7 | 1.4 |
| 0.05-0.1% | 7,007 | 49.1 | -0.9 | -2.1 | 6,911 | 50.3 | +0.3 | -0.5 | 4,255 | 49.2 | -0.8 | -2.0 | 4,195 | 49.3 | -0.7 | -1.1 |
| 0.1-0.25% | 13,166 | 51.4 | +1.4 | 1.8 | 12,450 | 50.5 | +0.5 | 0.4 | 8,671 | 51.7 | +1.7 | 1.8 | 8,106 | 49.6 | -0.4 | -1.0 |
| 0.25-0.5% | 5,898 | 53.7 | +3.7 | 3.5 | 5,013 | 53.5 | +3.5 | 3.0 | 4,650 | 54.2 | +4.2 | 3.4 | 3,885 | 53.5 | +3.5 | 2.2 |
| 0.5-1% | 1,393 | 51.0 | +1.0 | 0.3 | 1,078 | 55.3 | +5.3 | 1.4 | 1,182 | 51.0 | +1.0 | 0.5 | 928 | 55.6 | +5.6 | 1.3 |
| 1-2% | 152 | 45.4 | -4.6 | -1.5 | 103 | 61.2 | +11.2 | 1.7 | 119 | 44.5 | -5.5 | -1.4 | 90 | - | - | - |
| 2% or more | 11 | - | - | - | 7 | - | - | - | 10 | - | - | - | 5 | - | - | - |

**Group 2**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 53,187 | 51.1 | +1.1 | 2.4 | 50,171 | 52.4 | +2.4 | 6.2 | 23,053 | 50.3 | +0.3 | 0.3 | 22,167 | 50.8 | +0.8 | 0.9 |
| < 0.05% | 8,779 | 49.1 | -0.9 | -1.0 | 8,713 | 49.9 | -0.1 | -0.3 | 4,053 | 48.5 | -1.4 | -0.2 | 4,034 | 49.5 | -0.5 | -0.4 |
| 0.05-0.1% | 8,248 | 50.1 | +0.1 | 1.1 | 8,098 | 50.9 | +0.9 | 1.5 | 3,900 | 49.4 | -0.6 | -0.2 | 3,786 | 50.5 | +0.5 | 0.8 |
| 0.1-0.25% | 18,755 | 50.4 | +0.4 | 0.5 | 18,348 | 52.4 | +2.4 | 3.9 | 8,400 | 49.7 | -0.3 | -0.6 | 8,463 | 50.5 | +0.5 | -0.3 |
| 0.25-0.5% | 13,018 | 52.6 | +2.6 | 3.3 | 11,479 | 53.9 | +3.9 | 5.3 | 5,288 | 52.0 | +2.0 | 1.6 | 4,805 | 51.3 | +1.3 | 1.4 |
| 0.5-1% | 4,012 | 55.3 | +5.3 | 3.3 | 3,196 | 57.2 | +7.2 | 5.0 | 1,297 | 55.7 | +5.6 | 2.0 | 1,000 | 56.4 | +6.4 | 2.2 |
| 1-2% | 359 | 50.1 | +0.2 | -1.0 | 328 | 60.7 | +10.8 | 3.9 | 105 | 47.6 | -2.2 | -0.5 | 79 | - | - | - |
| 2% or more | 16 | - | - | - | 9 | - | - | - | 10 | - | - | - | 0 | - | - | - |

**Group 3**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 70,081 | 51.2 | +1.2 | 3.4 | 67,262 | 52.3 | +2.3 | 7.2 | 22,348 | 49.6 | -0.4 | -0.8 | 23,222 | 49.7 | -0.3 | -0.6 |
| < 0.05% | 10,360 | 49.5 | -0.5 | -0.0 | 10,452 | 50.6 | +0.6 | 1.5 | 3,617 | 48.7 | -1.3 | -0.4 | 3,663 | 50.3 | +0.3 | 0.4 |
| 0.05-0.1% | 9,912 | 50.2 | +0.2 | 1.5 | 9,844 | 50.9 | +0.9 | 1.7 | 3,395 | 50.5 | +0.5 | 1.0 | 3,487 | 49.1 | -0.9 | -0.2 |
| 0.1-0.25% | 24,240 | 50.4 | +0.4 | 1.1 | 23,399 | 52.5 | +2.5 | 4.9 | 7,959 | 49.4 | -0.6 | -0.6 | 8,325 | 49.8 | -0.2 | -0.8 |
| 0.25-0.5% | 18,442 | 52.1 | +2.1 | 2.9 | 17,399 | 53.0 | +3.0 | 4.9 | 5,582 | 49.9 | -0.2 | -1.3 | 5,988 | 49.8 | -0.2 | -0.7 |
| 0.5-1% | 6,329 | 55.1 | +5.1 | 4.5 | 5,630 | 54.9 | +4.9 | 5.0 | 1,634 | 49.3 | -0.7 | -0.1 | 1,636 | 48.5 | -1.5 | -0.4 |
| 1-2% | 751 | 58.7 | +8.7 | 2.7 | 507 | 55.2 | +5.3 | 1.4 | 152 | 59.9 | +9.9 | 0.2 | 115 | 56.5 | +6.5 | 0.6 |
| 2% or more | 47 | - | - | - | 31 | - | - | - | 9 | - | - | - | 8 | - | - | - |

**Group 4**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 48,404 | 51.5 | +1.5 | 3.7 | 45,288 | 52.0 | +2.0 | 4.8 | 21,489 | 51.3 | +1.3 | 2.3 | 20,487 | 52.0 | +2.0 | 3.3 |
| < 0.05% | 10,472 | 50.1 | +0.1 | -0.7 | 10,432 | 51.1 | +1.1 | 1.4 | 5,019 | 49.3 | -0.7 | -1.1 | 5,024 | 50.3 | +0.3 | 0.1 |
| 0.05-0.1% | 9,368 | 51.4 | +1.4 | 2.5 | 9,200 | 51.4 | +1.4 | 1.7 | 4,525 | 52.0 | +2.0 | 2.1 | 4,527 | 51.0 | +1.0 | 1.7 |
| 0.1-0.25% | 18,015 | 51.0 | +1.0 | 2.1 | 16,993 | 52.7 | +2.7 | 4.1 | 8,234 | 50.8 | +0.8 | 1.3 | 7,806 | 53.2 | +3.2 | 3.2 |
| 0.25-0.5% | 8,697 | 53.5 | +3.5 | 4.3 | 7,344 | 52.5 | +2.4 | 3.7 | 3,252 | 54.0 | +4.0 | 3.3 | 2,766 | 53.0 | +3.0 | 2.2 |
| 0.5-1% | 1,738 | 56.0 | +6.0 | 1.9 | 1,265 | 52.5 | +2.5 | 2.3 | 449 | 55.5 | +5.5 | 1.5 | 360 | 57.8 | +7.8 | 3.1 |
| 1-2% | 112 | 48.2 | -1.8 | 1.1 | 52 | - | - | - | 10 | - | - | - | 4 | - | - | - |
| 2% or more | 2 | - | - | - | 2 | - | - | - | 0 | - | - | - | 0 | - | - | - |

**All groups**

| today's move | all dev, yesterday the same way: rows | today's way % | lift | t | all dev, yesterday the other way: rows | today's way % | lift | t | third 3, yesterday the same way: rows | today's way % | lift | t | third 3, yesterday the other way: rows | today's way % | lift | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all sizes | 207,035 | 51.2 | +1.2 | 6.6 | 196,168 | 52.1 | +2.1 | 10.9 | 90,363 | 50.6 | +0.6 | 1.9 | 87,763 | 50.8 | +0.8 | 2.3 |
| < 0.05% | 37,347 | 49.6 | -0.4 | -0.7 | 37,482 | 50.6 | +0.6 | 1.2 | 17,275 | 49.1 | -0.9 | -1.7 | 17,399 | 50.2 | +0.2 | 0.5 |
| 0.05-0.1% | 34,535 | 50.3 | +0.3 | 1.3 | 34,053 | 50.9 | +0.9 | 2.7 | 16,075 | 50.3 | +0.3 | 0.8 | 15,995 | 50.0 | +0.0 | -0.4 |
| 0.1-0.25% | 74,176 | 50.7 | +0.7 | 3.5 | 71,190 | 52.2 | +2.2 | 7.5 | 33,264 | 50.4 | +0.4 | 1.3 | 32,700 | 50.7 | +0.7 | 1.2 |
| 0.25-0.5% | 46,055 | 52.7 | +2.7 | 7.4 | 41,235 | 53.2 | +3.2 | 8.7 | 18,772 | 52.3 | +2.2 | 3.6 | 17,444 | 51.5 | +1.5 | 1.9 |
| 0.5-1% | 13,472 | 54.9 | +4.9 | 5.8 | 11,169 | 55.3 | +5.3 | 7.2 | 4,562 | 52.2 | +2.2 | 1.2 | 3,924 | 53.0 | +3.1 | 2.2 |
| 1-2% | 1,374 | 54.1 | +4.2 | 1.3 | 990 | 57.3 | +7.4 | 3.6 | 386 | 51.6 | +1.6 | -0.9 | 288 | 58.0 | +8.1 | 2.2 |
| 2% or more | 76 | - | - | - | 49 | - | - | - | 29 | - | - | - | 13 | - | - | - |

## 5. Today with part of yesterday taken away

sign(today - w x yesterday) against today's call alone. w = 1 is a book with today as a momentum member and yesterday as a reversal member, both scaled by the same 20-day volatility.

**Group 1**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 52.08 | +0.00 | - | - | - | - | 51.36 | +0.00 | - | 52.45 | +0.00 | - |
| today - 1 x yesterday | 26.7 | 48.3 | 51.14 | -0.93 | -2.2 | - | - | - | 51.55 | +0.19 | 0.3 | 50.93 | -1.51 | -2.7 |
| today - 0.5 x yesterday | 15.9 | 49.4 | 51.89 | -0.19 | -0.7 | - | - | - | 51.95 | +0.59 | 1.5 | 51.85 | -0.60 | -1.7 |
| today - 0.25 x yesterday | 8.3 | 49.6 | 52.01 | -0.06 | -0.4 | - | - | - | 51.73 | +0.37 | 1.6 | 52.16 | -0.29 | -1.4 |
| vs group: today - 1 x yesterday | 29.8 | 48.1 | 50.96 | -1.11 | -2.6 | - | - | - | 51.52 | +0.16 | 0.3 | 50.68 | -1.77 | -3.1 |
| vs group: today - 0.5 x yesterday | 21.5 | 47.8 | 51.14 | -0.93 | -2.8 | - | - | - | 51.45 | +0.09 | 0.2 | 50.98 | -1.46 | -3.3 |
| vs group: today - 0.25 x yesterday | 16.9 | 47.3 | 51.16 | -0.92 | -3.3 | - | - | - | 51.33 | -0.03 | -0.1 | 51.07 | -1.38 | -3.7 |
| always 1 |  |  | 50.17 |  |  | - |  |  | 50.42 |  |  | 50.04 |  |  |

**Group 2**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 52.02 | +0.00 | - | 54.74 | +0.00 | - | 52.35 | +0.00 | - | 50.96 | +0.00 | - |
| today - 1 x yesterday | 25.9 | 50.0 | 52.04 | +0.01 | 0.0 | 52.68 | -2.06 | -2.6 | 52.35 | +0.00 | 0.0 | 51.54 | +0.58 | 1.4 |
| today - 0.5 x yesterday | 15.2 | 50.6 | 52.21 | +0.18 | 0.9 | 54.18 | -0.56 | -1.0 | 52.33 | -0.02 | -0.1 | 51.55 | +0.59 | 1.9 |
| today - 0.25 x yesterday | 8.1 | 50.7 | 52.13 | +0.11 | 0.9 | 54.51 | -0.23 | -0.7 | 52.39 | +0.03 | 0.2 | 51.24 | +0.28 | 1.4 |
| vs group: today - 1 x yesterday | 28.5 | 49.4 | 51.71 | -0.31 | -1.1 | 52.76 | -1.98 | -2.4 | 52.03 | -0.32 | -0.7 | 51.10 | +0.14 | 0.3 |
| vs group: today - 0.5 x yesterday | 19.6 | 49.8 | 51.96 | -0.06 | -0.3 | 53.67 | -1.07 | -1.8 | 52.20 | -0.15 | -0.5 | 51.26 | +0.30 | 0.9 |
| vs group: today - 0.25 x yesterday | 14.7 | 49.9 | 51.99 | -0.04 | -0.2 | 54.12 | -0.63 | -1.6 | 52.34 | -0.01 | -0.0 | 51.06 | +0.10 | 0.3 |
| always 1 |  |  | 51.09 |  |  | 52.30 |  |  | 50.35 |  |  | 51.53 |  |  |

**Group 3**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.87 | +0.00 | - | 54.01 | +0.00 | - | 52.06 | +0.00 | - | 49.55 | +0.00 | - |
| today - 1 x yesterday | 25.8 | 50.1 | 51.91 | +0.04 | 0.1 | 53.81 | -0.20 | -0.5 | 51.90 | -0.15 | -0.4 | 50.04 | +0.48 | 1.1 |
| today - 0.5 x yesterday | 15.2 | 50.7 | 52.07 | +0.20 | 1.2 | 54.31 | +0.30 | 1.0 | 52.11 | +0.05 | 0.2 | 49.82 | +0.27 | 0.9 |
| today - 0.25 x yesterday | 7.9 | 50.8 | 52.00 | +0.13 | 1.3 | 54.36 | +0.35 | 2.0 | 52.05 | -0.01 | -0.1 | 49.61 | +0.05 | 0.3 |
| vs group: today - 1 x yesterday | 27.8 | 49.8 | 51.78 | -0.09 | -0.4 | 53.53 | -0.48 | -1.1 | 51.88 | -0.17 | -0.4 | 49.95 | +0.40 | 0.9 |
| vs group: today - 0.5 x yesterday | 18.8 | 50.1 | 51.92 | +0.05 | 0.2 | 53.81 | -0.20 | -0.6 | 52.13 | +0.07 | 0.2 | 49.82 | +0.27 | 0.8 |
| vs group: today - 0.25 x yesterday | 13.7 | 50.1 | 51.90 | +0.03 | 0.2 | 53.82 | -0.19 | -0.7 | 52.09 | +0.04 | 0.2 | 49.78 | +0.23 | 0.9 |
| always 1 |  |  | 50.93 |  |  | 50.97 |  |  | 50.91 |  |  | 50.91 |  |  |

**Group 4**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.98 | +0.00 | - | 55.02 | +0.00 | - | 51.30 | +0.00 | - | 52.01 | +0.00 | - |
| today - 1 x yesterday | 25.8 | 49.1 | 51.52 | -0.46 | -1.4 | 53.20 | -1.82 | -1.6 | 50.96 | -0.34 | -0.7 | 51.72 | -0.28 | -0.6 |
| today - 0.5 x yesterday | 15.4 | 49.9 | 51.95 | -0.03 | -0.1 | 54.53 | -0.49 | -0.7 | 51.34 | +0.04 | 0.1 | 52.00 | -0.00 | -0.0 |
| today - 0.25 x yesterday | 8.2 | 50.4 | 52.05 | +0.06 | 0.4 | 54.50 | -0.52 | -1.0 | 51.43 | +0.13 | 0.6 | 52.13 | +0.13 | 0.6 |
| vs group: today - 1 x yesterday | 28.6 | 48.7 | 51.26 | -0.73 | -2.3 | 52.78 | -2.24 | -2.1 | 50.84 | -0.46 | -1.0 | 51.34 | -0.66 | -1.4 |
| vs group: today - 0.5 x yesterday | 20.2 | 48.9 | 51.52 | -0.46 | -1.9 | 53.65 | -1.37 | -1.7 | 50.93 | -0.37 | -1.0 | 51.65 | -0.35 | -1.0 |
| vs group: today - 0.25 x yesterday | 15.3 | 49.3 | 51.76 | -0.23 | -1.1 | 53.91 | -1.11 | -1.5 | 51.17 | -0.13 | -0.5 | 51.88 | -0.13 | -0.4 |
| always 1 |  |  | 50.94 |  |  | 55.04 |  |  | 50.09 |  |  | 50.90 |  |  |

**All groups**

| call | differs from today's call: % of rows | right where it differs % | all dev: accuracy % | minus today's, points | t | third 1: accuracy % | minus today's, points | t | third 2: accuracy % | minus today's, points | t | third 3: accuracy % | minus today's, points | t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today: sign(RET_1) | 0.0 | - | 51.97 | +0.00 | - | 54.28 | +0.00 | - | 51.84 | +0.00 | - | 51.23 | +0.00 | - |
| today - 1 x yesterday | 26.0 | 49.5 | 51.72 | -0.25 | -1.9 | 53.52 | -0.76 | -1.7 | 51.73 | -0.11 | -0.3 | 51.05 | -0.18 | -0.9 |
| today - 0.5 x yesterday | 15.4 | 50.2 | 52.05 | +0.08 | 0.3 | 54.32 | +0.03 | -0.1 | 51.94 | +0.11 | 0.8 | 51.29 | +0.07 | -0.1 |
| today - 0.25 x yesterday | 8.1 | 50.5 | 52.05 | +0.08 | 1.1 | 54.41 | +0.13 | 0.9 | 51.93 | +0.10 | 1.0 | 51.27 | +0.04 | -0.0 |
| vs group: today - 1 x yesterday | 28.5 | 49.2 | 51.50 | -0.47 | -3.2 | 53.28 | -1.00 | -2.3 | 51.59 | -0.24 | -1.0 | 50.76 | -0.47 | -2.0 |
| vs group: today - 0.5 x yesterday | 19.8 | 49.3 | 51.70 | -0.27 | -2.5 | 53.76 | -0.52 | -1.7 | 51.73 | -0.11 | -0.7 | 50.91 | -0.31 | -1.8 |
| vs group: today - 0.25 x yesterday | 14.9 | 49.3 | 51.76 | -0.21 | -2.3 | 53.89 | -0.39 | -1.6 | 51.80 | -0.03 | -0.3 | 50.93 | -0.30 | -2.0 |
| always 1 |  |  | 50.84 |  |  | 51.78 |  |  | 50.45 |  |  | 50.84 |  |  |

Files: results/ret2_moves_calls.csv, ret2_moves_two_day.csv, ret2_moves_two_day_relative.csv, ret2_moves_against.csv, ret2_moves_against_relative.csv, ret2_moves_same_size.csv, ret2_moves_same_size_relative.csv, ret2_moves_minus.csv.
