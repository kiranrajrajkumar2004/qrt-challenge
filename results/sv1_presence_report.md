# Report days: SIGNED_VOLUME_1 reported or missing (all dev, from day 0; exploratory)

Made by `python sv1_presence.py`. Dev rows only; the sealed block stays closed. Not part of the restart's fixed list: nothing here is a decision.

## Calls on each side

| slice | side | rows | share | sign(RET_1) | always 1 | gap | mean abs RET_1 | mean abs target |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all dev | report day | 78,437 | 19% | 51.15% | 52.19% | -1.04 | 0.224% | 0.212% |
| third 1 | report day | 12,891 | 19% | 54.37% | 53.18% | +1.19 | 0.261% | 0.264% |
| third 2 | report day | 31,396 | 20% | 50.61% | 52.99% | -2.38 | 0.221% | 0.204% |
| third 3 | report day | 34,150 | 19% | 50.42% | 51.07% | -0.65 | 0.213% | 0.199% |
| group 1 | report day | 12,530 | 18% | 48.63% | 52.02% | -3.39 | 0.200% | 0.180% |
| group 1, third 3 | report day | 8,120 | 18% | 49.24% | 51.37% | -2.13 | 0.230% | 0.202% |
| group 2 | report day | 20,253 | 20% | 52.16% | 52.63% | -0.47 | 0.234% | 0.220% |
| group 2, third 3 | report day | 8,820 | 20% | 51.08% | 52.63% | -1.55 | 0.226% | 0.207% |
| group 3 | report day | 27,298 | 20% | 51.36% | 52.00% | -0.63 | 0.254% | 0.248% |
| group 3, third 3 | report day | 8,960 | 20% | 49.61% | 50.57% | -0.96 | 0.232% | 0.236% |
| group 4 | report day | 18,356 | 20% | 51.43% | 52.09% | -0.66 | 0.186% | 0.171% |
| group 4, third 3 | report day | 8,250 | 20% | 51.77% | 49.66% | +2.11 | 0.163% | 0.149% |
| all dev | other day, reported | 28,368 | 7% | 52.92% | 51.07% | +1.85 | 0.212% | 0.227% |
| third 1 | other day, reported | 4,776 | 7% | 56.09% | 49.56% | +6.53 | 0.248% | 0.269% |
| third 2 | other day, reported | 11,076 | 7% | 53.07% | 51.50% | +1.57 | 0.213% | 0.229% |
| third 3 | other day, reported | 12,516 | 7% | 51.57% | 51.27% | +0.30 | 0.198% | 0.210% |
| group 1 | other day, reported | 4,824 | 7% | 51.89% | 50.08% | +1.80 | 0.195% | 0.211% |
| group 1, third 3 | other day, reported | 3,192 | 7% | 52.16% | 49.62% | +2.54 | 0.209% | 0.228% |
| group 2 | other day, reported | 7,140 | 7% | 52.94% | 52.35% | +0.59 | 0.215% | 0.223% |
| group 2, third 3 | other day, reported | 3,120 | 7% | 52.50% | 53.04% | -0.54 | 0.202% | 0.203% |
| group 3 | other day, reported | 9,558 | 7% | 53.61% | 51.03% | +2.58 | 0.235% | 0.252% |
| group 3, third 3 | other day, reported | 3,138 | 7% | 49.04% | 51.31% | -2.26 | 0.211% | 0.219% |
| group 4 | other day, reported | 6,846 | 7% | 52.66% | 50.50% | +2.16 | 0.190% | 0.208% |
| group 4, third 3 | other day, reported | 3,066 | 7% | 52.61% | 51.14% | +1.47 | 0.167% | 0.187% |
| all dev | other day, missing | 296,398 | 74% | 52.10% | 50.47% | +1.63 | 0.208% | 0.218% |
| third 1 | other day, missing | 48,938 | 73% | 54.08% | 51.62% | +2.46 | 0.261% | 0.265% |
| third 2 | other day, missing | 116,000 | 73% | 52.05% | 49.67% | +2.38 | 0.201% | 0.211% |
| third 3 | other day, missing | 131,460 | 74% | 51.40% | 50.74% | +0.66 | 0.194% | 0.207% |
| group 1 | other day, missing | 51,456 | 75% | 52.93% | 49.72% | +3.21 | 0.171% | 0.194% |
| group 1, third 3 | other day, missing | 34,048 | 75% | 53.24% | 49.76% | +3.48 | 0.192% | 0.219% |
| group 2 | other day, missing | 75,965 | 73% | 51.90% | 50.57% | +1.34 | 0.220% | 0.231% |
| group 2, third 3 | other day, missing | 33,280 | 74% | 50.79% | 51.10% | -0.31 | 0.200% | 0.215% |
| group 3 | other day, missing | 100,487 | 73% | 51.84% | 50.63% | +1.22 | 0.245% | 0.252% |
| group 3, third 3 | other day, missing | 33,472 | 73% | 49.59% | 50.96% | -1.37 | 0.231% | 0.236% |
| group 4 | other day, missing | 68,490 | 73% | 52.06% | 50.68% | +1.39 | 0.166% | 0.172% |
| group 4, third 3 | other day, missing | 30,660 | 73% | 52.01% | 51.20% | +0.81 | 0.147% | 0.154% |

## Tail edges on each side (points; buckets within the side)

| feature | side | all dev | third 1 | third 2 | third 3 |
| --- | --- | --- | --- | --- | --- |
| f23 | report day | +4.40 | +17.15 | +1.34 | +2.61 |
| f23 | other day, reported | +14.10 | +26.78 | +12.82 | +9.58 |
| f23 | other day, missing | +9.49 | +15.92 | +9.67 | +6.70 |
| f13z_k10 | report day | +4.69 | +15.13 | +1.69 | +3.98 |
| f13z_k10 | other day, reported | +5.11 | +7.95 | +4.42 | +4.95 |
| f13z_k10 | other day, missing | +9.10 | +16.96 | +10.27 | +5.06 |
| f15 | report day | +3.90 | +11.20 | +3.73 | +1.36 |
| f15 | other day, reported | +9.05 | +22.75 | +8.70 | +3.06 |
| f15 | other day, missing | +7.81 | +15.13 | +7.66 | +5.15 |
| f09_k20 | report day | +2.83 | +8.38 | +2.46 | +1.30 |
| f09_k20 | other day, reported | +17.37 | +30.02 | +17.34 | +10.39 |
| f09_k20 | other day, missing | +1.34 | -0.74 | -0.19 | +3.34 |
| f10_k20 | report day | +2.60 | +9.23 | +2.77 | -0.56 |
| f10_k20 | other day, reported | +19.56 | +28.03 | +19.40 | +9.11 |
| f10_k20 | other day, missing | +2.49 | -0.18 | +0.21 | +4.84 |
| f33 | report day | +1.08 | +9.84 | +0.37 | -1.48 |
| f33 | other day, reported | +14.54 | +25.78 | +15.29 | +8.93 |
| f33 | other day, missing | +4.90 | +5.77 | +2.66 | +6.36 |
| f01 | report day | +1.98 | +3.72 | -0.06 | +3.22 |
| f01 | other day, reported | +4.30 | +1.67 | +5.50 | +5.18 |
| f01 | other day, missing | +3.42 | +4.59 | +2.21 | +3.44 |
| f08_k1 | report day | +2.23 | +5.79 | -2.10 | +3.10 |
| f08_k1 | other day, reported | +2.95 | -1.67 | +1.80 | +4.95 |
| f08_k1 | other day, missing | +2.99 | +3.10 | +2.04 | +3.91 |

## Report days

- Report days (more than half a date's rows have SIGNED_VOLUME_1): 407 of 2046 dev dates (19.9%).
- Share of rows with SIGNED_VOLUME_1 on a date, 5th / 25th / 50th / 75th / 95th percentile: 9% / 9% / 9% / 9% / 100%.
- On other days, 24 allocations have it on more than half their rows (the ones that always report).
- Gaps between report days in the rebuilt time order (slots: count): 0: 1, 2: 2, 3: 5, 4: 31, 5: 357, 7: 3, 8: 1, 9: 5, 12: 1. Mostly 5: one day a week.
- Test dates: 22 of 120 are report days.
