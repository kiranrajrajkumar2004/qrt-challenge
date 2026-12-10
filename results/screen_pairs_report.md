# Restart, step 1: the pairs and the sweep (all dev, from day 0)

Dev rows only (time 0-2015); the sealed block stays closed. Rules: CLAUDE.md, "Restart", step 1, and "Pairs"; the choices they leave open are in `screen_pairs.py`'s docstring. Made by `python screen_pairs.py`.

- **Tail edge**: the share of rows going up tomorrow in the top bucket (of 10) minus the bottom bucket, in points. Positive = momentum, negative = reversal.
- **Gain** = |tail edge of the pair| minus |tail edge of its feature alone|, on the rows where the partner has a reading (choice 2; for most partners, every row of the set).
- 100 random copies with the partner shuffled; its missing rows stay in place (choice 1). A pair must beat its feature alone (gain above 0), beat its copies, and pass the singles' thirds and groups (or turnover thirds) tests on its own tail edge.
- A written pair must beat 95 of its own copies. A sweep try must beat 95 of the copies' best over all the sweep's tries in its group set, with each try on its own copies' scale first (standardized; Kiran, 10 Dec).
- Written pairs: 5 of 130 tries pass. Sweep: 44 of 7,300 tries pass (on raw gains, kept for the record: 3).

## Counts by group set

| group set | written: pass / tries | sweep: pass / tries | sweep bar (z) |
| --- | --- | --- | --- |
| all | 1 / 26 | 31 / 1500 | 4.27 |
| 1 | 1 / 26 | 1 / 1450 | 4.48 |
| 2 | 0 / 26 | 4 / 1450 | 4.19 |
| 3 | 3 / 26 | 4 / 1450 | 4.33 |
| 4 | 0 / 26 | 4 / 1450 | 4.79 |

Passing sweep tries by partner: f06_k10 1, f14_k10 4, f14_k3 7, f14_k5 6, f17 2, f20 9, f22 1, f31_k10 2, f31_k20 1, f31_k3 1, f31_k5 2, f39 8.

## Written pairs

Each cell: gain in points, copies beaten (of 100), and the pair's direction (m = momentum, r = reversal). **pass** = beats its feature alone and 95 copies, and passes the thirds and groups tests.

| pair | k | reasoned | all | g1 | g2 | g3 | g4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 3 | m | -0.44 (21) m | -2.22 (5) m | +0.64 (58) m | +0.11 (49) r | -0.14 (28) m |
| P4 | 5 | m | -0.51 (10) r | +2.33 (94) m | +0.85 (79) r | +2.21 (99) r **pass** | -1.32 (18) m |
| P4 | 10 | m | -0.05 (43) m | -1.43 (6) m | +1.24 (60) r | -0.34 (1) m | +0.07 (34) m |
| P4 | 20 | m | +1.87 (100) r **pass** | +3.19 (94) r | +1.32 (79) r | -0.83 (13) r | +1.35 (57) r |
| P1 | - | r | -0.98 (19) m | +1.22 (96) m **pass** | -0.19 (33) m | -2.04 (8) m | -2.07 (55) m |
| P3 | 3 | m | -1.72 (0) m | -1.94 (1) m | -0.64 (24) m | +0.74 (91) r | -2.99 (0) m |
| P3 | 5 | m | -0.81 (5) r | -1.19 (13) m | -1.12 (11) m | +3.02 (100) r **pass** | +0.08 (56) r |
| P3 | 10 | m | -1.52 (0) r | -0.13 (49) m | -2.78 (0) m | +3.32 (99) r **pass** | -0.01 (57) r |
| P3 | 20 | m | -3.13 (0) r | -1.39 (7) m | -3.34 (1) m | +0.26 (62) r | -3.27 (0) m |
| P8 | - | m | -0.48 (11) m | -0.88 (19) m | +0.37 (69) m | -0.57 (26) m | -0.06 (57) m |
| P6 | 3 | m | -6.48 (95) m | -7.05 (38) m | -8.62 (43) m | -6.45 (95) m | -4.25 (94) m |
| P6 | 5 | m | -6.91 (80) m | -6.09 (57) m | -7.97 (59) m | -7.00 (80) m | -6.62 (50) m |
| P6 | 10 | m | -5.38 (100) m | -5.70 (56) m | -5.98 (91) m | -6.56 (89) m | -3.39 (94) m |
| P6 | 20 | m | -4.18 (100) m | -3.94 (52) m | -6.24 (75) m | -4.00 (100) m | -3.10 (94) m |
| P7 | 3 | m | -5.31 (99) m | -1.54 (96) m | -6.70 (73) m | -5.29 (94) m | -5.71 (50) m |
| P7 | 5 | m | -6.08 (74) m | -4.26 (32) m | -6.84 (75) m | -5.88 (82) m | -6.61 (18) m |
| P7 | 10 | m | -5.61 (74) m | -4.94 (7) m | -5.62 (80) m | -6.25 (55) m | -5.13 (58) m |
| P7 | 20 | m | -4.08 (98) m | -2.99 (44) m | -6.71 (38) m | -2.65 (99) m | -3.84 (73) m |
| P5 | 3 | m | -1.80 (73) m | -2.86 (99) m | -2.94 (52) m | -0.02 (11) m | -2.87 (43) m |
| P5 | 5 | m | -1.43 (10) r | -6.19 (38) m | -2.12 (50) r | -1.02 (24) m | -0.80 (29) r |
| P5 | 10 | m | -1.68 (70) m | -2.68 (91) m | -3.41 (5) m | +0.07 (43) m | -1.22 (50) m |
| P5 | 20 | m | -3.45 (10) m | -2.59 (79) m | -3.75 (37) r | -3.12 (5) m | -3.48 (42) r |
| P2 | 3 | m | -2.21 (36) r | -3.85 (82) r | -2.29 (99) m | -0.11 (14) r | -1.82 (96) r |
| P2 | 5 | m | -1.13 (70) r | -5.54 (84) r | -1.50 (95) m | -0.40 (95) r | -0.53 (78) r |
| P2 | 10 | m | -2.21 (33) m | -3.69 (56) r | -3.00 (43) m | -0.51 (14) m | -2.11 (27) r |
| P2 | 20 | m | -2.84 (91) m | -3.12 (78) m | -3.88 (59) m | -2.43 (80) m | -3.66 (60) m |

Passing written pairs in full:

| pair | k | set | edge | alone | gain | copies | thirds 1-2-3 | groups or turnover thirds | matches reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P4 | 5 | 3 | -3.36 | -1.15 | +2.21 | 99 | -3.49 / -1.84 / -5.19 | -3.79 / -2.38 / -3.79 | no |
| P4 | 20 | all | -2.41 | -0.54 | +1.87 | 100 | -3.50 / -1.37 / -2.94 | -4.95 / -2.35 / -2.19 / -3.40 | no |
| P1 | - | 1 | +7.62 | +6.39 | +1.22 | 96 | - / +5.73 / +8.65 | +4.15 / +11.98 / +6.41 | no |
| P3 | 5 | 3 | -4.34 | -1.33 | +3.02 | 100 | -8.73 / -3.42 / -1.93 | -3.94 / -5.34 / - | no |
| P3 | 10 | 3 | -3.97 | +0.65 | +3.32 | 99 | -7.06 / -3.28 / -2.22 | -4.18 / -3.35 / - | no |

## The sweep: passing tries

Copies: how many of the 100 copies' best standardized gains over the set's tries it beats.

### Shared (all groups): 31 of 1500

| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | groups 1-4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f10_k20 | f39 | top | +19.56 | +4.88 | +14.69 | 99 | +31.02 / +19.57 / +10.87 | +9.26 / +15.11 / +23.98 / +20.34 |
| f09_k20 | f39 | top | +17.37 | +3.81 | +13.56 | 99 | +28.72 / +18.21 / +10.02 | +2.03 / +14.19 / +21.86 / +20.13 |
| f32_k20 | f39 | top | +16.39 | +3.97 | +12.42 | 99 | +24.57 / +18.11 / +8.89 | +2.66 / +12.36 / +22.88 / +14.45 |
| f16_k20 | f39 | top | +16.18 | +4.55 | +11.63 | 98 | +27.34 / +17.91 / +8.10 | +9.19 / +12.44 / +20.54 / +16.75 |
| f33 | f39 | top | +14.54 | +5.89 | +8.65 | 99 | +25.78 / +15.29 / +8.93 | +8.08 / +13.74 / +16.89 / +15.51 |
| f12 | f39 | top | +11.56 | +3.88 | +7.68 | 99 | +22.60 / +9.93 / +8.14 | +10.22 / +10.19 / +13.01 / +11.63 |
| f35 | f39 | top | +12.23 | +4.62 | +7.61 | 99 | +17.45 / +13.78 / +8.63 | +7.16 / +13.42 / +11.30 / +14.96 |
| f34_k10 | f39 | top | +10.01 | +3.37 | +6.64 | 97 | +21.97 / +9.27 / +4.65 | +4.45 / +7.37 / +11.89 / +13.27 |
| f30_k20 | f31_k10 | bottom | -5.16 | -1.35 | +3.80 | 99 | -8.79 / -4.68 / -4.34 | -1.41 / -3.93 / -5.44 / -7.88 |
| f30_k20 | f31_k20 | bottom | -5.12 | -1.35 | +3.77 | 99 | -9.02 / -4.66 / -4.20 | -1.29 / -3.80 / -5.63 / -7.64 |
| f30_k20 | f31_k5 | bottom | -4.97 | -1.35 | +3.62 | 99 | -8.56 / -4.63 / -4.03 | -0.82 / -3.90 / -5.19 / -7.89 |
| f09_k20 | f20 | top | +7.12 | +3.68 | +3.44 | 97 | +11.89 / +6.04 / +6.13 | +3.86 / +6.56 / +7.71 / +8.79 |
| f16_k20 | f20 | top | +7.61 | +4.17 | +3.44 | 98 | +12.73 / +5.77 / +7.25 | +4.61 / +7.18 / +8.79 / +8.39 |
| f10_k20 | f20 | top | +7.89 | +4.50 | +3.39 | 98 | +12.44 / +6.05 / +7.49 | +4.56 / +7.95 / +8.31 / +9.25 |
| f30_k20 | f31_k3 | bottom | -4.60 | -1.35 | +3.25 | 99 | -7.15 / -4.65 / -3.70 | -0.87 / -2.78 / -4.62 / -8.29 |
| f32_k20 | f20 | top | +6.85 | +3.72 | +3.13 | 99 | +10.95 / +4.80 / +6.83 | +3.63 / +7.79 / +8.16 / +5.98 |
| f04z_k20 | f17 | top | +5.84 | +2.86 | +2.98 | 99 | +8.86 / +4.91 / +5.63 | +14.07 / +5.49 / +4.23 / +3.68 |
| f01 | f17 | top | +5.22 | +2.89 | +2.34 | 96 | +8.58 / +3.66 / +5.21 | +10.03 / +4.45 / +4.87 / +2.62 |
| f13z_k10 | f14_k5 | top | +10.03 | +7.91 | +2.12 | 98 | +19.80 / +9.76 / +6.21 | +10.48 / +10.97 / +11.37 / +6.56 |
| f03a | f14_k5 | top | +5.05 | +2.97 | +2.08 | 97 | +7.84 / +3.46 / +5.19 | +9.43 / +1.58 / +4.73 / +4.17 |
| f33 | f20 | top | +6.96 | +4.93 | +2.03 | 99 | +11.42 / +5.63 / +6.40 | +7.50 / +7.18 / +4.86 / +8.95 |
| f12 | f14_k3 | top | +4.77 | +2.76 | +2.01 | 95 | +8.74 / +3.36 / +4.07 | +0.16 / +8.15 / +2.49 / +6.49 |
| f24 | f14_k5 | top | +9.58 | +7.62 | +1.96 | 97 | +19.90 / +8.60 / +6.04 | +6.20 / +11.72 / +10.40 / +7.76 |
| f33 | f14_k3 | top | +6.82 | +4.90 | +1.92 | 99 | +9.39 / +5.85 / +6.63 | +6.81 / +8.24 / +4.98 / +7.72 |
| f34_k10 | f20 | top | +4.77 | +2.87 | +1.90 | 96 | +7.10 / +3.21 / +5.24 | +2.39 / +5.78 / +4.34 / +5.18 |
| f35 | f20 | top | +5.71 | +3.83 | +1.88 | 97 | +9.71 / +4.29 / +5.36 | +3.76 / +6.27 / +4.79 / +7.38 |
| f28 | f14_k5 | top | +4.50 | +2.70 | +1.80 | 97 | +6.04 / +2.83 / +4.86 | +6.98 / +2.27 / +3.81 / +5.04 |
| f36 | f14_k10 | bottom | -2.10 | -0.34 | +1.76 | 99 | -2.35 / -1.46 / -2.48 | -1.25 / -2.16 / -1.85 / -2.87 |
| f13z_k10 | f14_k10 | top | +9.65 | +7.91 | +1.74 | 99 | +19.45 / +8.34 / +6.79 | +7.04 / +10.28 / +10.97 / +8.61 |
| f15 | f22 | top | +8.87 | +7.13 | +1.73 | 98 | +17.00 / +9.12 / +5.43 | +6.58 / +9.31 / +8.22 / +10.96 |
| f36 | f06_k10 | bottom | -1.96 | -0.34 | +1.62 | 96 | -3.43 / -1.50 / -1.71 | -1.53 / -0.24 / -2.62 / -3.25 |

### Group 1: 1 of 1450

| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | turnover thirds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f01 | f14_k3 | top | +12.68 | +6.31 | +6.37 | 100 | - / +9.19 / +14.06 | +11.99 / +12.79 / +12.98 |

### Group 2: 4 of 1450

| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | turnover thirds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f30_k20 | f31_k10 | top | +7.35 | +1.86 | +5.49 | 97 | +10.42 / +3.67 / +11.57 | +2.36 / +4.13 / +11.34 |
| f30_k20 | f31_k5 | top | +7.12 | +1.86 | +5.26 | 97 | +9.02 / +3.50 / +11.54 | +2.45 / +3.94 / +10.97 |
| f12 | f14_k3 | top | +8.15 | +3.13 | +5.02 | 100 | +13.95 / +6.00 / +7.74 | +6.66 / +5.19 / +12.32 |
| f36 | f14_k10 | top | +3.97 | +1.04 | +2.93 | 100 | +1.06 / +2.83 / +5.55 | +4.05 / +2.47 / +4.92 |

### Group 3: 4 of 1450

| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | turnover thirds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f15 | f14_k5 | top | +9.96 | +6.79 | +3.17 | 98 | +18.75 / +10.17 / +1.33 | +10.43 / +9.95 / +10.27 |
| f24 | f14_k5 | top | +10.51 | +7.59 | +2.92 | 98 | +19.94 / +11.26 / +0.12 | +10.05 / +8.81 / +12.92 |
| f13z_k5 | f14_k10 | top | +11.86 | +9.54 | +2.32 | 97 | +20.75 / +13.25 / +1.03 | +13.50 / +11.87 / +10.12 |
| f27_h2 | f14_k3 | bottom | +4.59 | +2.61 | +1.99 | 96 | +6.03 / +3.77 / +4.88 | +6.61 / +6.13 / +1.00 |

### Group 4: 4 of 1450

| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | turnover thirds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| f35 | f20 | top | +7.61 | +3.80 | +3.81 | 96 | +11.62 / +4.60 / +9.54 | - / +2.92 / +10.02 |
| f03a | f14_k3 | top | +4.44 | +0.70 | +3.74 | 96 | +3.30 / +1.65 / +6.40 | +4.09 / +5.29 / +3.36 |
| f34_k3 | f14_k3 | bottom | +6.04 | +2.37 | +3.67 | 98 | +8.23 / +6.67 / +4.45 | +2.21 / +5.89 / +9.93 |
| f33 | f20 | top | +8.95 | +5.60 | +3.34 | 98 | +16.25 / +5.36 / +10.70 | - / +5.91 / +10.50 |

## The sweep: largest standardized gains, passing or not

| set | feature | partner | half | edge | alone | gain | z | own copies | best-copy (std) | thirds | cross | alone beaten |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | f33 | f39 | top | +14.54 | +5.89 | +8.65 | 7.1 | 100 | 99 | ok | ok | yes |
| all | f32_k20 | f39 | top | +16.39 | +3.97 | +12.42 | 6.7 | 100 | 99 | ok | ok | yes |
| all | f10_k20 | f39 | top | +19.56 | +4.88 | +14.69 | 6.2 | 100 | 99 | ok | ok | yes |
| all | f09_k20 | f39 | top | +17.37 | +3.81 | +13.56 | 5.8 | 100 | 99 | ok | ok | yes |
| all | f30_k20 | f31_k5 | bottom | -4.97 | -1.35 | +3.62 | 5.8 | 100 | 99 | ok | ok | yes |
| all | f32_k20 | f20 | top | +6.85 | +3.72 | +3.13 | 5.7 | 100 | 99 | ok | ok | yes |
| 1 | f36 | f14_k5 | top | +4.21 | +0.29 | +3.92 | 5.4 | 100 | 100 | no | ok | yes |
| 1 | f01 | f14_k3 | top | +12.68 | +6.31 | +6.37 | 5.4 | 100 | 100 | ok | ok | yes |
| 1 | f36 | f14_k3 | top | +4.67 | +0.29 | +4.38 | 5.3 | 100 | 100 | no | ok | yes |
| 1 | f36 | f14_k3 | bottom | -1.94 | +0.29 | +1.65 | 4.6 | 100 | 97 | no | ok | yes |
| 1 | f07 | f20 | top | -3.07 | -0.39 | +2.67 | 4.4 | 99 | 93 | ok | ok | yes |
| 1 | f07 | f14_k10 | top | -3.53 | -0.35 | +3.17 | 4.4 | 100 | 93 | ok | ok | yes |
| 2 | f12 | f14_k3 | top | +8.15 | +3.13 | +5.02 | 5.3 | 100 | 100 | ok | ok | yes |
| 2 | f36 | f14_k10 | top | +3.97 | +1.04 | +2.93 | 4.6 | 100 | 100 | ok | ok | yes |
| 2 | f27_h4 | f14_k10 | top | +5.55 | +1.91 | +3.64 | 4.6 | 100 | 99 | no | ok | yes |
| 2 | f30_k20 | f31_k5 | top | +7.12 | +1.86 | +5.26 | 4.4 | 100 | 97 | ok | ok | yes |
| 2 | f30_k20 | f31_k10 | top | +7.35 | +1.86 | +5.49 | 4.3 | 100 | 97 | ok | ok | yes |
| 2 | f30_k20 | f31_k20 | top | +7.26 | +1.86 | +5.39 | 4.2 | 100 | 94 | ok | ok | yes |
| 3 | f12 | f39 | top | +13.01 | -0.35 | +12.66 | 6.7 | 100 | 99 | no | no | yes |
| 3 | f33 | f39 | top | +16.89 | +3.04 | +13.84 | 6.7 | 100 | 99 | ok | no | yes |
| 3 | f32_k20 | f39 | top | +24.37 | +2.66 | +21.71 | 6.6 | 100 | 99 | ok | no | yes |
| 3 | f34_k10 | f39 | top | +11.72 | +1.37 | +10.35 | 5.3 | 100 | 99 | ok | no | yes |
| 3 | f09_k20 | f39 | top | +23.91 | +2.89 | +21.02 | 5.2 | 100 | 99 | ok | no | yes |
| 3 | f10_k20 | f39 | top | +24.79 | +3.02 | +21.77 | 5.1 | 100 | 99 | ok | no | yes |
| 4 | f34_k3 | f14_k3 | bottom | +6.04 | +2.37 | +3.67 | 6.2 | 100 | 98 | ok | ok | yes |
| 4 | f33 | f20 | top | +8.95 | +5.60 | +3.34 | 5.8 | 100 | 98 | ok | ok | yes |
| 4 | f03a | f14_k3 | top | +4.44 | +0.70 | +3.74 | 5.6 | 100 | 96 | ok | ok | yes |
| 4 | f35 | f20 | top | +7.61 | +3.80 | +3.81 | 5.5 | 100 | 96 | ok | ok | yes |
| 4 | f03a | f14_k10 | top | +3.51 | +0.70 | +2.82 | 4.7 | 100 | 94 | ok | ok | yes |
| 4 | f34_k3 | f39 | top | +15.18 | +2.08 | +13.10 | 4.7 | 100 | 94 | ok | no | yes |

## Partners: how the copies shuffle them

Same half: how often a copy keeps a row in the same half as the real partner. If independent: the share it would have if the copy had nothing to do with the real partner (0.5 for even halves); near 1 the test cannot work. With a reading: the share of dev rows where the partner has one.

| partner | shuffle | same half | if independent | with a reading |
| --- | --- | --- | --- | --- |
| f05 | 30-slot blocks, per group | 0.505 | 0.503 | 1.00 |
| f06_k3 | 30-slot blocks, per group | 0.551 | 0.554 | 1.00 |
| f06_k5 | 30-slot blocks, per group | 0.528 | 0.529 | 1.00 |
| f06_k10 | 30-slot blocks, per group | 0.504 | 0.505 | 1.00 |
| f14_k3 | 30-slot blocks, per allocation | 0.539 | 0.538 | 1.00 |
| f14_k5 | 30-slot blocks, per allocation | 0.516 | 0.515 | 1.00 |
| f14_k10 | 30-slot blocks, per allocation | 0.502 | 0.501 | 1.00 |
| f17 | 30-slot blocks, per allocation | 0.657 | 0.500 | 1.00 |
| f20 | swapped between allocations of the group | 0.492 | 0.500 | 0.99 |
| f25_k3 | 30-slot blocks, per group | 0.507 | 0.505 | 1.00 |
| f25_k5 | 30-slot blocks, per group | 0.504 | 0.507 | 1.00 |
| f25_k10 | 30-slot blocks, per group | 0.514 | 0.516 | 1.00 |
| f25_k20 | 30-slot blocks, per group | 0.538 | 0.537 | 1.00 |
| f26_k3 | 30-slot blocks, per group | 0.507 | 0.508 | 1.00 |
| f26_k5 | 30-slot blocks, per group | 0.509 | 0.510 | 1.00 |
| f26_k10 | 30-slot blocks, per group | 0.523 | 0.521 | 1.00 |
| f26_k20 | 30-slot blocks, per group | 0.545 | 0.544 | 1.00 |
| f31_k3 | 30-slot blocks, per allocation | 0.504 | 0.501 | 0.26 |
| f31_k5 | 30-slot blocks, per allocation | 0.505 | 0.501 | 0.26 |
| f31_k10 | 30-slot blocks, per allocation | 0.505 | 0.501 | 0.26 |
| f31_k20 | 30-slot blocks, per allocation | 0.503 | 0.501 | 0.26 |
| f37 | 30-slot blocks, per allocation | 0.505 | 0.500 | 1.00 |
| f38 | 30-slot blocks of whole dates | 0.684 | 0.687 | 1.00 |
| f39 | swapped between allocations of the group | 0.836 | 0.841 | 0.81 |
| f22 | swapped between allocations of the group | 0.517 | 0.500 | 1.00 |
| f18_k3 | 30-slot blocks, per allocation | 0.501 | 0.500 | 1.00 |
| f18_k5 | 30-slot blocks, per allocation | 0.502 | 0.500 | 1.00 |
| f18_k10 | 30-slot blocks, per allocation | 0.502 | 0.500 | 1.00 |
| f18_k20 | 30-slot blocks, per allocation | 0.502 | 0.500 | 1.00 |

Run time: 3.2 min. Files: results/screen_pairs_written.csv, results/screen_pairs_sweep.csv.
