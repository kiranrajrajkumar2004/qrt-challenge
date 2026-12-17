# Predicting tomorrow's direction: QRT Data Challenge #167

My write-up of the pipeline I designed for [Challenge Data #167](https://challengedata.ens.fr/challenges/167), *Asset Allocation Performance Forecasting*, run by Qube Research & Technologies (QRT). Each row is one systematic strategy (an *allocation*) on one date. The task is to predict whether its next-day return is positive, and the score is plain accuracy.

**Result:** 0.5095 on the private leaderboard, above QRT's own LightGBM benchmark (0.5091), with a model I locked in before its final tests and never changed.

## Summary

- **The baseline to beat is `sign(RET_1)`:** call tomorrow the way today went. On the development dates it is right 51.67% of the time, against 50.76% for always calling up. QRT's LightGBM benchmark, walked forward over 813 development dates, tied it (51.16% against 51.18%).
- **My submitted model, `ridge_600`, starts from that baseline.** For each row it asks one question: will today's move carry on tomorrow? A pooled ridge regression on six inputs answers it, and the call is flipped where the answer is no. The model is refitted every 21 trading days on the 600 days before.
- **I validated walk-forward only.** I wrote the rules and settings down before seeing results, and logged every model run. The last 456 training dates stayed sealed until I had frozen the code with SHA-256 hashes, and then I opened them once.
- **I never picked on the sealed block or the leaderboard.** A report-only blend led ridge_600 on the sealed block, and I kept ridge_600 (section 5).

The gain held from development to the sealed block, and the final score beat QRT's benchmark:

| walk-forward | ridge_600 | `sign(RET_1)` | gain |
| --- | --- | --- | --- |
| development (1,441 dates) | 52.06% | 51.67% | +0.39 points (t 3.15) |
| sealed block, opened once (456 dates) | 51.97% | 51.60% | +0.37 points (t 2.02) |

| leaderboard | ridge_600 | QRT's LightGBM benchmark |
| --- | --- | --- |
| public part (15,935 rows) | 0.5062 | 0.5079 |
| **private part (the other 15,935 rows), which decides the ranking** | **0.5095** | 0.5091 |

A point is one percentage point of accuracy. On the public part, ridge_600 also finished 4 rows behind `sign(RET_1)`, on dates where "tomorrow goes the way of today" barely worked (section 6).

## 1. The data

- **Rows.** 527,073 training rows: 278 allocations in 4 groups, on 2,522 dates. The test has 31,870 rows on 120 dates.
- **Columns.** The allocation's last 20 daily returns (`RET_1` is today's), 20 signed volumes (`SIGNED_VOLUME_1` is missing on about 74% of rows), its median daily turnover and its group.
- **Time order.** The date labels (`TS`) are shuffled. But a row on day t+1 repeats the same allocation's `RET_1` to `RET_19` from day t as its `RET_2` to `RET_20`, so I chained the dates into one timeline (`qrt_order_split.py`, which reads no targets). I call its positions *slots* below. A slot is about one trading day; a few hold two dates.
- **The test dates** don't chain onto the timeline: none lines up with any other date within 8 days. They most likely come after the training period, spread out, so one model fitted at the end calls dates that may span years.
- **My split.** Development: slots 0–2015 (2,046 dates). Then an embargo of 20 slots, then the sealed block: the last 456 dates (slots 2036–2485).

What development shows:
- **The day effect is mostly within groups.** Date-and-group means explain 14.9% of the target's variance, against 6.2% for date means alone.
- **Momentum faded.** `sign(RET_1)` was right 54.3%, 51.8% and 51.2% of the time in the three thirds of development. The test looks like late development.
- **The returns are rough first readings.** When the same day's return is reported again a day later, its sign matches only 88–89% of the time (96% for older days).

## 2. The rules, written before results

I kept the full rulebook, with every setting and the reason for each change, in [CLAUDE.md](CLAUDE.md).

1. **An input sees only its own row and date:** the row's 20 days, turnover and group, and the other rows on the same date. Nothing is estimated from other dates, except the models' own fits and two per-allocation traits (section 4), each made only on slots before the ones it is used on.
2. **Walk-forward only.** A decision every 21 slots, made only on the slots before it, with no gap. I never picked anything on random-row or date-mixed cross-validation, or on the public leaderboard.
3. **The sealed block stays closed** (no targets, no statistics) until the pick rule is written down and the code is frozen with hashes. It is run once.
4. **Every model run is a logged try.** A change of model, input, setting or window after a run makes a new try, and every try raises the bar that all of them must clear (section 4).

## 3. A rule-based pipeline first

Before any machine learning, I ran a rule-based pipeline on development, adapted from one I had built earlier for crypto data:
- **Screen:** 39 hand-made features (the group's move, trends, ranks within the group, flows, volatility, and others), alone and in pairs. Each was sorted into ten buckets and tested against 100 time-shuffled copies. Much of it carried information, but nearly all of it was momentum: the thing `sign(RET_1)` already uses. The screen read all of development, so this pipeline's development results are partly in-sample.
- **Grid:** at each decision, every passing signal was tried over lookbacks and thresholds on the window. A setting was kept only if its worst neighbouring setting still scored well.
- **Books:** the best signals voted together, in 24 combinations of voting rules, stops and fallbacks.
- **Result:** the best book beat `sign(RET_1)` by 0.17 points (t 1.1), and none passed a placebo test. A simple switch did about as well: per group, use whichever of `sign(RET_1)`, always up, or the opposite of `sign(RET_1)` did best on the window. I kept both as yardsticks.

An earlier version, with four fixed validation folds, picked `sign(RET_1)` both times I ran it.

## 4. The model

### The question

I had each model predict whether `sign(RET_1)` will be right, not whether the return will be up:
- **Today's direction** s is +1 when `RET_1` is above 0 and −1 when it is below. A flat or missing `RET_1` counts as up.
- **The label** is 1 where tomorrow went the way of today's move, else 0.
- **The call** is `sign(RET_1)` where the predicted probability is 0.5 or more, and the opposite where it is below.

A model that learns only the average gives `sign(RET_1)` back, so every gain or loss comes from the rows it flips. Asked "up or down?" instead, a regularized model falls back toward always up, which is much weaker here.

### Inputs

Inputs on a 0–1 scale are *turned* into agreement with today's move: x becomes 0.5 + s × (x − 0.5). The ridge uses six:

| input | what it measures |
| --- | --- |
| size | today's move over the allocation's own 20-day volatility, through the normal CDF, turned: how big today's move is for this allocation |
| days 2–5 | the mean of `RET_2` to `RET_5` over the 20-day volatility, × √4, through the normal CDF, turned: did the four days before go the same way as today? |
| group move | the group's mean return today over the group's own 20-day volatility, through the normal CDF, turned: did the group move the same way? |
| s | today's direction, so that up and down days can differ |
| follow-through | the correlation between the allocation's `RET_1` and its next-day return over the window |
| drift | the share of the allocation's window rows that went up, turned |

- **Follow-through and drift** are the per-allocation traits from rule 1. Each is pulled toward its group's value: (n × own + 600 × group) ÷ (n + 600), where n is the allocation's rows in the window.
- **Cross-fitting.** Inside the window, each third's rows get traits measured on the other two thirds, so no training row's own target feeds its inputs. The calls after the decision use traits from the whole window.
- **Late groups.** Groups 2, 4 and 1 join the data after group 3. A group gets model calls only once it has 600 slots of history; until then its rows keep `sign(RET_1)`.

### Four models, two windows

I wrote down all the settings before the first run:
- **Pooled ridge:** a linear fit of the 0/1 label on the six standardized inputs, with one set of numbers for every allocation. Penalty 1,000; the constant isn't penalized.
- **Hierarchical:** a linear fit in which each allocation gets its own constant, direction, size and days 2–5 numbers, and each group its own group-move number. An allocation's numbers are pulled toward its group's (empirical Bayes). Each allocation keeps the share spread² ÷ (spread² + noise²) of its own difference from the group. Noise is the standard error of its own number; spread is how much the group's allocations truly differ, measured in the window. It is solved directly, with no sampler.
- **LightGBM and XGBoost:** shallow trees on the six inputs plus 42 more features: depth 4, at least 3,000 rows per leaf, L2 20, 70% of rows and columns per tree, learning rate 0.05, 200 rounds, three seeds averaged.
- **Windows:** the 600 slots before each decision, or every slot before it.

That makes 8 tries, each refitted at the 68 development decisions (slots 600 to 2007) and graded on slots 600–2015.

### The exam

- **Gain** is measured date by date: the model's P&L minus `sign(RET_1)`'s, where a date's P&L is 2 × (accuracy − 0.5). Its **excess Sharpe** is the mean ÷ the standard deviation × √252. Its **t** is the mean ÷ the standard deviation × √(dates).
- **The floor.** Each try also runs at two neighbouring settings: penalty 100 and 10,000, the spread halved and doubled, or 100 and 400 rounds. Its floor is the lowest excess Sharpe of the three.
- **The placebo bar.** Each of 1,000 placebos flips the sign of every logged try's daily gain at random, per 30-slot block (the same flips for all tries), and keeps the best floor across the tries. A try passes when its floor beats 950 of them and its t is at least 2. Every new try is one more chance to get lucky, so it raises the bar.

| try | floor | t | placebos beaten (bar +0.91) | gain, written setting | passes |
| --- | --- | --- | --- | --- | --- |
| ridge_600 | +1.32 | 3.15 | 996 | +0.39 points | yes |
| ridge_all | +1.24 | 2.96 | 993 | +0.35 | yes |
| hier_600 | +0.94 | 2.24 | 957 | +0.40 | yes |
| hier_all | +1.23 | 2.94 | 993 | +0.39 | yes |
| lgbm_600 | −0.30 | −0.73 | 74 | +0.01 | no |
| lgbm_all | +0.10 | 0.25 | 335 | +0.19 | no |
| xgb_600 | −0.26 | −0.61 | 87 | +0.05 | no |
| xgb_all | +0.24 | 0.57 | 455 | +0.16 | no |

What this shows:
- **The linear models pass and the trees don't.** The trees get worse with more rounds: with a label this noisy, more trees fit more noise.
- **The gain is mostly drift.** In the ridge, drift has the biggest number, then days 2–5 (negative: after a run of days the same way, today's move is less likely to carry on) and size. About 70% of the flips turn a down call into an up call, for allocations that tend to rise. The numbers move over time: in the later sealed fits, days 2–5 counted for almost nothing, and follow-through counted as much as drift.
- **It sits mostly in group 3:** +1.14 points there, against −0.06 to +0.29 in the other groups.
- **It fades as the model ages.** A fit scored on every later development slot gains about +0.3 points in its first half-year, and +0.15 to +0.23 three years on. This matters because one last fit calls all 120 test dates.
- **Development is a little optimistic.** I chose the inputs after studying development, so the sealed block is the clean test.

With the highest floor, ridge_600 became my pick: I locked it in before anything else ran. My first written rule would have picked among the four passes on the sealed block; fixing one pick in advance keeps the sealed number a clean test.

### Extra tries, for information only

After the lock-in I ran six more tries, and they joined the log. The bar over all 14 tries is +1.10, and ridge_600 still beats 992 of 1,000 placebos.
- **Shorter windows lose** to `sign(RET_1)`: the ridge by 0.59 points on 20 slots and by 0.27 on 120. On 20 slots only 48.9% of the flips are right: what one short window learns reverses in the next.
- **A blend**, the mean of the ridge's and the hierarchical model's probabilities on 600 slots, is about level with ridge_600: +0.42 points, floor +1.22.

## 5. The freeze and the sealed test

- **The freeze.** I wrote the pick, its gate, the lines to report and the SHA-256 of the 22 files the sealed run reads (its code, the earlier results it uses and the data) into the rulebook. The sealed script refuses to run unless every hash matches, and it refuses a second run.
- **The gate.** ridge_600 calls the test rows if, on the sealed block, its excess Sharpe is above 0 and its daily P&L correlates under 0.5 with always up's. Otherwise the submission is `sign(RET_1)`.
- **The run.** The same refits at the 22 sealed decisions, graded on 456 dates (118,560 rows). The other development passes ran beside it as report-only lines, never to be picked.

| line | accuracy | gain | excess Sharpe | t |
| --- | --- | --- | --- | --- |
| **ridge_600 (the pick)** | 51.97% | +0.37 points | +1.50 | 2.02 |
| ridge_all (report only) | 51.86% | +0.26 | +0.89 | 1.19 |
| hier_600 (report only) | 52.10% | +0.50 | +1.31 | 1.77 |
| hier_all (report only) | 51.97% | +0.37 | +1.36 | 1.83 |
| blend on 600 (report only) | 52.10% | +0.50 | +1.58 | 2.12 |
| `sign(RET_1)` | 51.60% | 0 | 0 | 0 |
| always up | 50.16% | −1.44 | −2.19 | −2.94 |
| best book (yardstick) | 51.40% | −0.20 | −0.39 | −0.53 |

- **ridge_600 passed the gate,** with gains in both halves of the block (excess Sharpe +0.73 and +2.31) and a correlation of 0.12 with always up.
- **All four report-only lines gained too,** so the development passes held up. I kept ridge_600: switching after this run would have been picking on the sealed block, and the blend's lead over it has a t of only 1.03.
- **The rule-based book lost** to `sign(RET_1)` here.
- **The submission:** ridge_600 fitted once more on slots 1886–2485, then its calls on the 31,870 test rows. It flips 25.6% of `sign(RET_1)`'s calls (25.8% on the sealed block), and 56.0% of its calls are up.

## 6. The leaderboard

I submitted `sign(RET_1)` and always up once each as yardsticks, and selected ridge_600 by hand.

| submission | public score | right rows of 15,935 |
| --- | --- | --- |
| ridge_600 (selected) | 0.5062 | 8,066 |
| `sign(RET_1)` (yardstick, never selected) | 0.5064 | 8,070 |
| always up (yardstick) | 0.5033 | 8,020 |
| QRT's LightGBM benchmark | 0.5079 | |

- **The public part is exactly half the test rows.** 15,935 is the only row count below 31,870 that makes each of my three scores a whole number of right rows. A split that exact is most likely by rows, so the private half has the same 120 dates.
- **A tie on hard dates.** `sign(RET_1)` led always up by only 0.31 points on these rows, against 1.44 on the sealed block: "tomorrow goes the way of today" barely worked. ridge_600 finished 4 rows behind it, and the two files disagree on about 4,000 of these rows.
- **Within the expected range.** In the development and sealed walk-forwards, ridge_600 fell behind `sign(RET_1)` in 10–22% of 120-date samples, and the public part holds only half the rows.
- **I didn't change the pick** after seeing the public scores (rule 2).

### The private leaderboard

- **ridge_600 scored 0.5095** on the private part, which decides the final ranking. That put it at rank 1,647, above QRT's LightGBM benchmark (0.5091, rank 1,684). The site shows private scores only for the selected submission, so `sign(RET_1)`'s is unknown.
- **The margins are small.** The benchmark led by 0.0017 on the public part, and ridge_600 led by 0.0004 on the private part. Both gaps are inside the noise of 15,935 rows (about ±0.004), so the clean evidence for the model is still the sealed test.
- **The top of the board scores 0.8 to 0.9.** No forecast made on the day can get near that. Even knowing the majority direction of every group on every date would score about 62% (61.6% on development). Scores that high need each row's own outcome, so they must use information from after the date being forecast. I wanted a strategy that could run live, so every input uses only its own row and date, plus fits made on earlier dates (rule 1).

## 7. What I take away

- **`sign(RET_1)` is hard to beat.** Most hand-made features re-express it, and boosted trees tied it.
- **What added to it was knowledge about each allocation,** learned from the recent past and pulled toward its group: mainly its drift.
- **The gain is small,** about 0.4 points of accuracy, and it fades as the model ages. The test is likely years past the training data, so expect less there.
- **The pipeline's verdicts held up out of sample.** What passed on development gained on the sealed block, and what failed on development, the rule-based books, lost there too. The final score beat QRT's benchmark.
- **The process makes a number this small believable:** rules written before results, every try logged, a bar that rises with each try, a sealed block opened once for the pick, and no picking on the leaderboard.

## Credits

**The pipeline is my own design, from start to finish:** the rules, the validation, the choice of features and models, and every decision recorded in [CLAUDE.md](CLAUDE.md). Claude Code, Anthropic's AI coding assistant, helped me write the code to that design.

Two public repos for this challenge shaped my models. I used their methods and settings under their MIT licences. No code was copied from them: all the code in this repo was written new for it.
- **[MarcoGaloppo/qrt-hierarchical-bayes](https://github.com/MarcoGaloppo/qrt-hierarchical-bayes):** the hierarchical model (each allocation's numbers pulled toward its group's) and the days 2–5 input. His finding that one shared linear model only tied `sign(RET_1)`, while per-allocation numbers carried the gain, is why my models learn per-allocation traits. His model uses a Gibbs sampler with Student-t errors; mine is solved directly.
- **[lucaspaulien/qrt-allocation-returns](https://github.com/lucaspaulien/qrt-allocation-returns):** per-allocation traits shrunk toward a pooled value (his up-rate is close to my drift), the ridge penalty of 1,000, the tree settings, keeping the 0.5 threshold (moving it gained him nothing), and blending two models.

The challenge and its data belong to QRT and Challenge Data (ENS). The data is not in this repo.

## Reproducing it

- Put the four data files from the challenge page in this folder.
- `python qrt_order_split.py . qrt_date_order.csv` rebuilds the time order and the split.
- The rule-based pipeline: `screen.py`, `screen_pairs.py`, `grid.py`, `agreement.py`, then `books.py`.
- The models: `python models.py` (the 8 tries, about 36 minutes), then `python models.py --extra`.
- The sealed run: `python sealed.py --dry-run` rehearses it on development slots. `python sealed.py --open-sealed` ran once, and refuses now that its report exists.
- [CLAUDE.md](CLAUDE.md) is the rulebook, with the freeze table. `results/*.md` hold every report. Each `test_*.py` checks a script on made-up data with known answers.
