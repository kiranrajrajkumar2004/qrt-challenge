# Handoff to the ML step (12 Dec): what steps 1–3 and the public work taught us

Written at the end of the step 3 chat, for the chat that plans machine learning. CLAUDE.md is unchanged on purpose: Kiran rewrites the rules only after the ML brainstorm.

## Where things stand
- The restart pipeline ran steps 1–3 on dev. Nothing clearly beats `sign(RET_1)`.
- Kiran chose not to freeze (12 Dec). The sealed block (`time` 2016–2485) is still closed: no targets read, no statistics on it.
- Next: put machine learning into the pipeline. Kiran wants to try LightGBM, pooled ridge, XGBoost and a Bayesian (hierarchical) model.

## Step 3, the books (details: `books_report.md`)
- `sign(RET_1)`: 51.67% on the development walk-forward (slots 600–2015), Sharpe 3.79, falling across the thirds (5.80, 2.96, 2.64).
- Best book (Ball at 1.2, weighted, stops off, fallback on): 51.84%, +0.17 points. Excess Sharpe +0.46, t 1.1. It lost in the first two thirds.
- The fallback switch alone, with no books: 51.82%, excess Sharpe +0.53, t 1.3.
- Nothing passes the t-stat or the placebo.
- False passes on no-edge books: none 49%, the luck test 92% (the coin-flip books lose to `sign(RET_1)`, so the bar is low), the t-stat about 7%, the placebo about 6%.
- The placebo is the luck rule that stays honest: it keeps a book's own noise and streaks.

## Luck on a test of 120 dates (`sign(RET_1)`, dev walk-forward dates)
- One day's accuracy has a standard deviation of 7.5 points.
- 120 dates carry ±0.7 points of luck (one standard deviation); 60 dates carry ±1.0.
- The period matters more: over any 120 straight dev dates, `sign(RET_1)` scores 49.5% to 55.5%.

## Plain ML on our dev (7 Dec, `baselines_summary.csv`)
- QRT's LightGBM, walked forward over the last 813 dev dates: 51.16%. `sign(RET_1)`: 51.18%.
- By group (LightGBM against `sign(RET_1)`): g1 51.88 vs 52.41, g2 51.22 vs 51.03, g3 50.03 vs 49.54, g4 51.55 vs 51.79.
- It called 1 on 61% of rows.
- So a model alone adds nothing. What goes into it decides the result.

## The two leaderboards
- **Public board** (12 Dec): the top is 0.83. Madison's 0.5317 is about 200th.
- **The 0.6–0.8 public scores are not forecasts.** Public repos describe two tricks:
  - Real-price lookup: each group is a real stock exchange. Place the dates on the real calendar, rebuild each allocation from real stocks, and read the real next-day return from Yahoo Finance. One repo scored 0.61, then 0.67, and says plainly it is not a forecast.
  - Probing: flip blocks of predictions, watch the public score, and learn the public answers.
  - Little carries over: one repo saw the same people at 0.67 public / 0.55 final and 0.61 / 0.53.
- **Final board** (the season that ended in June 2026): the top is 0.5406 and 40th is 0.5231. Madison: 0.5252, 24th.
- **Public-board yardsticks:**
  - all ones 0.5033 (ours, 7 Dec);
  - `sign(RET_1)` 0.5064 (reported by two repos);
  - QRT's LightGBM 0.5079;
  - honest models 0.51–0.53.

## What public solutions use
- About 50 public repos cover challenge #167. All 30 or so real write-ups use ML:
  - mostly LightGBM;
  - also CatBoost, ridge and logistic regression;
  - a few neural nets, which did no better;
  - one hierarchical Bayesian model.
- The careful ones rebuilt the date order, as we did, and held out whole stretches of time.
- Gain over `sign(RET_1)` on the same days:

| repo | tested on | `sign(RET_1)` | their model | gain |
| --- | --- | --- | --- | --- |
| lucaspaulien | train, whole stretches in time order | 51.89% | 52.71% (ridge + LightGBM blend) | +0.82 |
| MarcoGaloppo | train, whole stretches in time order | 51.89% | 52.34% (hierarchical Bayes) | +0.45 |
| ryan-racer | public board | 50.64% | 51.40% (CatBoost) | +0.76 |
| najibnasr | public board | 50.64% | 51.22% (logistic + LightGBM) | +0.58 |

- No repo claims a top-40 final score. The best claim is 52.1%, about 100th of 800.
- **The library barely matters.** LightGBM, CatBoost and ridge land within about half a point of each other. Blends add almost nothing: the models agree on about 90% of rows (88% and 91% in two repos).

## Where their edge comes from
- **Each allocation's own momentum strength.**
  - The slope of tomorrow on today ranges from −0.03 to +0.26 across allocations.
  - It persists: the two halves of history correlate at 0.41.
  - Learning it per allocation, pulled toward the group's value, beat one shared model by +0.46 points (z 3.4).
  - Our feature 22 is a rough version, used only as an on/off condition.
- **Today's move in volatility units, plus a few earlier days**, combined with fitted weights rather than on/off votes.
- **Fitting up/down, not the size of the move**, so the most volatile allocations don't dominate.
- **What did not help:**
  - calling the whole market's direction (right on only 51.8% of days);
  - same-day ranks against other allocations;
  - deep nets, and large feature sets.
- **Each allocation's long-run drift** helped in their own checks but hurt on the public board.

## Cautions
- **Sealed block (rule 2):**
  - najibnasr's lockbox (the 250 newest dates) and ryan-racer's out-of-time holdout report scores on the newest training dates, which sit inside our sealed block. Never read or use those tables.
  - Other repos' checks over all of train include the sealed dates, diluted over about 2,500 dates.
- **Rule 4:** lucaspaulien's and MarcoGaloppo's repos are MIT-licensed, so their code could be reused with credit. But rule 4 says to write all code fresh. Kiran decides.

## Next: ML in the pipeline (for the brainstorm)
- **Kiran's models:** LightGBM, pooled ridge, XGBoost, Bayesian (hierarchical: per-allocation coefficients pulled toward the group's).
- **Installed on the laptop:** lightgbm 4.7.0 and scikit-learn 1.9.1. xgboost and catboost are not installed.
- **Rules the ML step touches:**
  - 6 (no ML);
  - 1 (no per-allocation traits learned from history; 22 is the one exception);
  - 4 (code from public repos).
  - "Training weights" (3 Dec) applies once a model is trained.
- **To settle:**
  1. The model's job: replace the books, or only overrule `sign(RET_1)` where it is weak?
  2. Inputs: raw lags, features 1–39, per-allocation traits measured on the window.
  3. A short list of model settings, written before any run.
  4. Training data: the 600-slot window, or all earlier dates?
  5. Judging: excess over `sign(RET_1)` with the placebo, as in step 3.
  6. One freeze for every candidate (`sign(RET_1)`, the best book, the ML versions), then one sealed run and the step 4 pick.

## Sources
- Challenge page: https://challengedata.ens.fr/challenges/167
- https://github.com/lucaspaulien/qrt-allocation-returns
- https://github.com/MarcoGaloppo/qrt-hierarchical-bayes
- https://github.com/PedroBerthold/QRT-Data-Challenge-Long-Short
- https://github.com/franzdafka/trust-or-short
- https://github.com/selouahdani/QRT_2026
- https://github.com/ryan-racer/QRT-Asset-Allocation-Performance-Forecasting (skip its holdout tables)
- https://github.com/najibnasr/qrt-challenge-167 (skip its lockbox tables)
- https://github.com/Nassim-Ta/QRT-Data-Challenge-2025
