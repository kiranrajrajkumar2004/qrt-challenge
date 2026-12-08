# 8 Dec findings

What Kiran asked about the overnight results on 8 Dec, and what the dev folds say. Every number below
is in results/findings_tables.md, made by `python findings.py`. Break-it, deflated Sharpe and PBO come
from results/book_draft_report.md. Dev folds only; the sealed block is still closed. Nothing here is
decided: the open choices are at the end.

## Words used here

- **Folds:** the 800 days at the end of the training data, just before the sealed block. They are cut into 4 back-to-back blocks of about 200 trading days (about 10 months each). Fold 0 is the oldest. Every score is on these days. Nothing is trained, so the folds are also where every choice was made: the book's scores are in-sample.
- **t:** the daily P&L against a coin flip. **t vs X:** the daily P&L minus X's on the same dates.
- **Points:** percentage points of accuracy.

## 1. What the draft book is

Five members, all momentum ideas ("what went up keeps going up"), measured in different ways:

| Member | What it reads | Votes on |
| --- | --- | --- |
| Streak (f12) | Up or down today, and how many days in a row | Every row |
| Turnover pair (f11_k20, f20 top) | Share of up days in the last 20 | The busier half of allocations, all groups |
| Group 1 pair (f04mm_k5, f06_k3 top) | Where group 1's 5-day path sits between its low and high | Group 1's wild days (29%) |
| Today vs last 5 days (f13z_k5) | Today's return against its own last 5 days | Group 4 |
| Other groups today (f07) | The other groups' average move today | Group 3 |

- **Each row hears 1 to 3 members.** The streak's votes are tiny: a 1-day streak votes 0.025, and its median vote is 0.05, against 0.24 to 0.38 for the others. So when members disagree, the streak usually loses: it wins 12% to 25% of disagreements in groups 1 to 3.
- **In practice:**
  - The streak decides most calls in groups 1 and 2. It is the only voter on 41% of group 1's rows and 59% of group 2's.
  - Group 1 hands over to the group 1 pair on its wild days.
  - "Other groups today" decides group 3: it wins 85% of disagreements.
  - Group 4 is the streak plus "today vs last 5 days", which mostly agree.

## 2. The book against sign(RET_1)

| Version | Accuracy | Sharpe | t | t vs always 1 | t vs sign(RET_1) |
| --- | --- | --- | --- | --- | --- |
| Draft book (5 members) | 51.74% | 4.00 | 7.2 | 2.9 | 2.6 |
| Without the turnover pair (4) | 51.68% | 3.62 | 6.5 | 2.7 | 2.7 |
| Without both sweep pairs (3) | 51.61% | 3.36 | 6.0 | 2.5 | 2.5 |
| Streak + other groups in group 3 (2) | 51.57% | 3.31 | 6.0 | 2.4 | 2.4 |
| sign(RET_1) alone | 51.18% | 2.58 | 4.6 | 1.5 | - |
| Always 1 | 50.74% | 1.09 | 1.95 | - | -1.5 |

- **Passes:** all 7 gates; the halves check (Sharpe 3.0 in folds 0-1, 5.0 in folds 2-3); break-it (Sharpe 3.62, 7/7 without its strongest member). PBO is 0.05, which is good.
- **Fails:** the deflated Sharpe is 0.80, under the usual 0.95. After counting the 2,395 tries of steps 2 and 3, the Sharpe isn't significant.
- **Against sign(RET_1), fold by fold:** t 0.1 / 2.2 / 0.7 / 1.9. The book is ahead in every fold, but clearly in only two.
- The plain t is a weak bar: always 1 already gets 1.95 on it.

## 3. Where the lead comes from: group 3

| Group | Book | sign(RET_1) | Always 1 | Book vs sign(RET_1) | Book vs always 1 |
| --- | --- | --- | --- | --- | --- |
| 1 | 52.56% | 52.41% | 49.81% | +0.1 (t 0.3) | +2.7 (t 3.3) |
| 2 | 51.09% | 51.03% | 51.27% | +0.1 (t 0.2) | -0.2 (t -0.3) |
| 3 | 51.26% | 49.54% | 51.07% | +1.7 (t 3.0) | +0.2 (t 0.3) |
| 4 | 52.10% | 51.79% | 50.79% | +0.3 (t 1.5) | +1.3 (t 1.9) |

- **Group 3 gives 0.44 of the book's 0.57-point lead** over sign(RET_1). The book is ahead there in all 4 folds.
- **Momentum fails in group 3:** 50.7 / 49.6 / 49.8 / 48.0 by fold, so below 50% in 3 of 4 and worst in the newest.
- **The book switches momentum off there** and follows the other groups' move today: 51.2%, about the same as saying 1 (51.1%).
- **The accuracy looks even across groups, for different reasons.** The book beats just saying 1 only in groups 1 and 4; in groups 2 and 3 it ties.

## 4. The two sweep pairs

- **Turnover pair: no momentum edge.** It calls 1 on 62% of its rows, which rose 51.3% of the time. Against saying 1 on those same rows, its t is only 1.1. Kiran's view (8 Dec): luck. Dropping it costs 0.06 points.
- **Group 1 pair: borderline.**
  - On group 1's wild days (29% of days) it gets 55.8%, where saying 1 gets 47.9% (t 4.4). It holds in both halves, and plain momentum jumps on the same days.
  - But counting all 5 group sets, its luck test is only about p = 0.05 (0.011 x 5).
- Together the two pairs add 0.13 points.

## 5. If-statements (conditions) on momentum

- **They all ran in step 3:** 20 features x 9 conditions x top or bottom half x 5 group sets = 1,800 tries. To pass, a try had to beat the feature alone and the best of 360 fake conditions. Only the 2 pairs above passed.
- **One clear pattern:** momentum works better right after volatility picks up.
  - When an allocation's last 3-5 days are wilder than its last 20: 51.8%, against 50.8% when calm. It's higher in all 4 folds.
  - When group 1's last 3 days are wilder than its last 20: 54.8% against 51.4%, also higher in all 4 folds.
  - Likely reason: calm days have tiny returns, and tiny returns have unreliable signs (rough first readings).
- **It doesn't raise the score.**
  - On calm rows momentum still gets about what saying 1 gets (50.8% against 50.6-50.9%).
  - So "momentum when volatile, else 1" scores 51.1-51.3%, against 51.18% for plain momentum.
  - Every row needs a call, and nothing better is available for the calm rows.
- An if-statement only helps inside a book, where another member makes the calls on the rows it skips.

## 6. Group features

- **Groups move together on the same day,** but that mostly doesn't carry to the next day. On any day, about 62% of a group's rows go the same way as the group as a whole.
- **"Group up today" was followed by most of the group up tomorrow on:**
  - group 1: 55.5% of days, but only in folds 2-3 (50.8 / 47.3 / 60.3 / 63.3);
  - group 2: 50.1%;
  - group 3: 50.2%;
  - group 4: 51.0%.
- **Even when the group call is right,** over a third of the group's rows go the other way. So group 1's 55.5% of days becomes 52.0% of rows.
- **Own momentum already carries most of the group's move:** it agrees with the group call on 60-63% of rows. A group feature adds little on top.
- **In step 2:**
  - Group 1's group features score 51.7-52.3%, about as good as own momentum there (52.4%). They failed only the halves gate, because the effect appears only in folds 2-3; own momentum in group 1 fails that gate too.
  - Groups 2 and 3 score 50.1-50.9%.
  - In group 4, only the 20-day group trend passed (51.2%).
- **Group 3 is not mean-reverting.** Its own group move predicts tomorrow on 50.2% of days, a coin flip. What works there is the other groups' move today (51.2%): group 3 seems to follow the others a day late.

## 7. The test set and the groups

- **The test has the same 4 groups and the same 278 allocations as training,** each in the same group. No allocation ever changes group.
- **Same mix:** about 25% of rows per group. 102 of the 120 test dates have all 4 groups.
- **The sealed block** has the same 276 allocations as the folds.
- **One oddity:** ALLOCATION_14 and ALLOCATION_46 (group 4) are on 102 test dates but only 19 training dates. No effect on us, because nothing is learned per allocation.
- **The challenge page** lists GROUP as "Anonymized Allocation group".
  - It has no rule against using GROUP, and nothing asking for one model for every allocation. Its terms-of-use page was not checked.
  - It does not say how the test relates to training in time, or how the public and private boards split.
- **CLAUDE.md allows it too:** rule 1 lists GROUP, and feature 21 tests every feature shared and per group. QRT's benchmark doesn't use GROUP.
- **The book is still one fixed rule for every allocation;** it reads a row's GROUP like it reads RET_1. So per-group members are a question about overfitting, not about the rules.
- **Groups really are different:** group-day averages explain 15% of the target's variance, against 6% for the whole market's day (CLAUDE.md).

## Open choices (Kiran's)

1. Drop the turnover pair? It adds 0.06 points.
2. Keep the group 1 pair?
3. Per-group members, or one rule for every group?
4. Group 1's group momentum is blocked only by the halves gate. Changing the gate now would be a choice made on results. A version with it could go into the pick rule instead.
5. The pick rule (at most 4 versions). For example:
   - sign(RET_1) for every group (51.18%);
   - the same, but group 3 follows the other groups (51.57%);
   - the per-group book without the turnover pair (51.68%).
