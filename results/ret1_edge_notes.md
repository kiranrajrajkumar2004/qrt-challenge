# sign(RET_1)'s edge: notes (9 Dec, written after the run)

What `results/ret1_edge_report.md` shows, in short. Every number comes from that report. It uses dev only (time 0–2015, from day 0) and is exploratory: it picks nothing, and the sealed block stays closed.

## Days of data
- The rebuilt order has 2,486 time slots (about one trading day each) holding 2,522 dates:
  - dev: 2,046 dates (slots 0–2015);
  - embargo: 20 dates;
  - sealed: 456 dates (slots 2036–2485).
- The 120 test dates sit outside the order.
- At 252 slots a year, dev is about 8 years, the sealed block about 1.8 years, and the whole order about 9.9 years.
- Groups join at different times:

| group | first dev slot | dev dates |
| --- | --- | --- |
| 3 | 0 | 1,988 |
| 2 | 493 | 1,480 |
| 4 | 533 | 1,419 |
| 1 | 991 | 983 |

- Only 876 dev dates have all four groups.

## Where sign(RET_1)'s edge comes from
- **Every group:** about 52.0% right, against 50.2–51.1% for always 1, with t 4.4–6.8.
- **Both sides:** up calls and down calls each beat their base rate by about 2 points, in every group.
- **The own move, not the group's:**
  - The allocation's move minus its group's average keeps most of the edge: 51.6% overall (t 11.4).
  - The group's direction alone does no better than always 1: 50.7% against 50.8%.
  - Group 1 is the exception: its group direction also works (51.7%, t 3.2).
- **It has faded:** 54.3% right in the first third of dev, 51.8% in the second, 51.2% in the last. In the last third:

| group | right, last third |
| --- | --- |
| 1 | 52.5% |
| 4 | 52.0% |
| 2 | 51.0%, below always 1 (51.5%) |
| 3 | 49.6%: the edge is gone |

## Does today's size matter? Yes
- **Same day, same group:** the bigger half of today's moves is right 2.3 points more often than the smaller half (t 8.4).
- **Against the allocation's own volatility:** measured against its own 20-day volatility, the gap is 2.6 points (t 10.1).
- **Everywhere:** the gap is positive in all four groups and in all three thirds of dev. It is smaller lately: 1.4–1.6 points in the last third (t 3.7–4.4).
- **By size:**
  - The smallest tenth of moves is a coin flip: 50.1–50.2% right.
  - The share right rises steadily to 54.9–55.1% for the largest tenth.
  - Large moves do not reverse.
- **Correlation:** the row-level correlation between size and being right is small (Spearman 0.02–0.03), because each row is a noisy yes or no. Its sign is the same in every group.
- **The group's move:** its size matters much less. Group 1 shows a clear link (Spearman 0.10), group 4 a weak one, and groups 2 and 3 none.

## Today's move in percent (`ret1_moves.py`, `results/ret1_moves_report.md`)
Same data: dev, from day 0. "Same way" means tomorrow goes in the direction of today's move. Edges are in points above the coin-flip line (tomorrow is up on 50.8% of rows), with t over dates.

- **Bigger moves continue more often, up to about 1%:**

| today's move | share of rows | edge, points | t |
| --- | --- | --- | --- |
| under 0.1% | 35% | +0.6 (a coin flip) | 3.4 |
| 0.1–0.25% | 35% | +1.7 | 8.7 |
| 0.25–0.5% | 22% | +3.5 | 11.1 |
| 0.5–1% | 7% | +4.9 | 7.8 |
| 1–2% | 0.9% (3,573 rows) | +5.1 | 3.2 |
| 2% or more | 284 rows | too few to tell | |

  - In the 1–2% band, continuation is stronger after up moves (+7.2) than after down moves (+2.8).
  - Nothing shows big moves reversing.
- **Groups hang together loosely:**
  - The median correlation of each strategy's daily move with the rest of its group is 0.19–0.30 in groups 2–4 and 0.50 in group 1.
  - A strategy moves against its group's average on 37–40% of rows, and with it (within 0.8–1.25x) on only about 5%.
- **Group-average moves are small:** the median is 0.05–0.06%. A group average of 0.5% or more happens on under 1% of days, and the largest in dev is 1.8%. So "the group moved 5%" never happens here.
- **The relative move** (today's move minus the group's average) predicts tomorrow's direction about as well as the move itself, and the edge grows with size:
  - under 0.05%: a coin flip;
  - 0.25–0.5%: +3.0 (t 10.2);
  - 0.5–1%: +5.1 (t 8.4).
  - "Beat the group, so up tomorrow" and "lagged the group, so down tomorrow" work about equally well.
- **Moving with the group:** a coin flip in groups 2–4 (t 0.2–1.5). Group 1 keeps an edge (+5.1, t 3.8).
- **Moving the same way as the group but less far** (the "up 1% while the group was up 5%" case): no reversal to call. Tomorrow goes the way of today's move slightly more often (+1.2, t 1.9).
- **Moving against the group:** tomorrow follows the strategy's own direction (+1.7, t 8.0; +5.9 for moves of 0.5–1%).

## Today and yesterday together (`ret2_moves.py`, `results/ret2_moves_report.md`)
Same data: dev, from day 0. Kiran's question: does the 2-day move (today + yesterday) predict tomorrow better than today alone? For example, after a big rise yesterday and a small drop today, is the drop just a step back before the trend goes on?

- **No. The 2-day move predicts worse than today alone, and so do the 3- and 5-day moves:**

| call | right, all dev | against today's call, points (t) | right, last third |
| --- | --- | --- | --- |
| today: sign(RET_1) | 51.97% | | 51.23% |
| yesterday alone: sign(RET_2) | 49.67% | −2.30 (−10.5) | 49.96% |
| 2-day: sign(RET_1 + RET_2) | 51.10% | −0.87 (−6.3) | 50.85% |
| 3-day | 50.90% | −1.07 (−7.9) | 51.17% |
| 5-day | 50.54% | −1.43 (−9.6) | 51.29% |
| today against the group | 51.63% | −0.34 (−4.1) | 50.70% |
| 2-day against the group | 50.86% | −1.11 (−7.5) | 50.42% |
| always 1 | 50.84% | | 50.84% |

  - No group gains from the 2-day move. Its best is group 3 in the last third, with +0.03 points (t 0.1).
  - At every size, the 2-day move's edge is about half of today's at the same size. Today's: +0.6, +1.7, +3.5, +4.9 and +5.1 points for moves under 0.1%, 0.1–0.25%, 0.25–0.5%, 0.5–1% and 1–2%. The 2-day move's: +0.0, +1.0, +1.3, +2.2 and +2.8.
- **Kiran's example, the step back:** when today went against yesterday but took back less than all of it, the 2-day call differs from today's. Tomorrow follows today's step back slightly more often:

| today took back, of yesterday's move | share of rows | tomorrow went yesterday's way | t |
| --- | --- | --- | --- |
| under 25% | 8% | 48.7% | −2.9 |
| 25–50% | 7% | 48.4% | −3.6 |
| 50–100% | 10% | 47.8% | −7.3 |
| 100–200% | 9% | 47.2% | −8.4 |
| 200% or more | 14% | 46.8% | −9.9 |
| (both days the same way: tomorrow continues) | 51% | 51.6% | 7.2 |

  - The coin-flip line is about 50%. When yesterday's move was 0.5–1% and today took back under a quarter of it, tomorrow went yesterday's way 47.3% of the time (t −1.8).
  - In the last third, the under-25% row is a coin flip (49.8%), and the 2-day call loses only 0.7 points where it differs (t −1.5).
  - Moves of 4% hardly exist here: 284 dev rows of 2% or more. The data's version of the example is "up 0.5% yesterday, down 0.1% today".
- **Yesterday's move reverses a little.** At the same size of today's move, today's call is 0.6–1.0 points surer when yesterday went the other way (moves under 1%). In the last third the gap is about 0.2 points. So 2 days in a row the same way continue slightly less than 1 day after a reversal (+1.6 against +2.4 points; last third +1.1 against +1.3).
- **Yesterday as a reversal vote adds nothing.** sign(today − w × yesterday) against today alone:
  - w = 1: −0.25 points (t −1.9). This is what a book gives with today as a momentum member and yesterday as a reversal member, on the same volatility scale.
  - w = 0.5: +0.08 (t 0.3).
  - w = 0.25: +0.08 (t 1.1).
  - Last third: −0.18 to +0.07 points, t 0 or below.

## Size tiers: can another feature beat sign(RET_1) inside a tier? (`ret1_tiers.py`, `results/ret1_tiers_report.md`)
Kiran's idea: sign(RET_1) is a coin flip on small moves and strong on big ones. So find a feature that beats it on small moves, or one that improves the big moves. The tiers of today's move are under 0.1%, 0.1–0.25%, 0.25–0.5% and 0.5% or more.

- **Nothing passed, in 1,200 tries:**
  - 19 candidate calls inside each tier, each tried both ways (momentum and reversal);
  - 11 ways to split each tier, looking for a half where sign(RET_1) is right less than half the time (so flipping it gains).
  - The bar, written before the run: better than sign(RET_1) in each third of dev, with t of 3 or more. It was checked pooled and per group.
- **Big moves can't be improved.** For moves of 0.25% or more, pooled over the groups, sign(RET_1) is right 52–58% over dev in every half of every split, and above 50% in every third. No kind of big move reverses, so there is nothing to flip.
  - Within single groups, a few thirds dip below 50%, mostly in group 3's last third, where its momentum died. None comes close to the bar.
- **Small moves:** nothing beats sign(RET_1) in all three thirds.
  - The best in the last third were up days of 10 (+0.97 points), always 1 (+0.74) and the 20-day move (+0.68).
  - All three lost in the middle third (−0.82 to −1.05). They follow whichever way the market drifted.
- **Bigger tiers:** every candidate loses to sign(RET_1), most by 1–5 points.
- **Weighting the parts of today's move:** we tried sign(own part + w × group part) for w = 0, 0.5, 1, 2, 3 and 5, and the group part alone.
  - w = 1, which is sign(RET_1), is the best over dev.
  - In the last third, the others are within 0.1 points of it or worse.

## Momentum on or off (`ret1_switch.py`, `results/ret1_switch_report.md`)
- **In the last third, momentum died in two groups.** Always 1 beat sign(RET_1) in group 2 (51.5% against 51.0%) and in group 3 (50.9% against 49.6%).
- **The test:** a walk-forward that switches between sign(RET_1) and always 1, whichever was right more often in the 600 slots before.
  - It re-picks every 21 slots, per group, per tier, or per group and tier.
  - It also runs with six overlapping books.
- **It did no better than sign(RET_1):**
  - Over slots 600–2015: +0.06 to +0.09 points (t 0.3 to 0.7) per group or per group and tier; −0.04 to −0.07 per tier.
  - In slots 600–1343 it lost a little (−0.06 to −0.17).
  - In the last third: +0.2 to +0.3 points (t 1.0 to 1.3).
  - Nearly all of that last-third gain came from group 3, which it moved to always 1 on 76–86% of its rows: +1.3 to +1.4 points there (t 1.8 to 2.2).

## What it suggests (nothing decided)
- **Within momentum, sign(RET_1) is the best rule on dev.** Nothing tested on 9 Dec beats it. That covers the 2-day and longer moves, 19 features inside size tiers, 11 splits of the tiers, the weighting of the group's move against the own move, and the switch.
- **Two sized features, if a book is built:**
  1. *Today's move, sized:* `RET_1` ÷ the strategy's own 20-day volatility, through the bell curve.
     - It makes the same calls as sign(RET_1), and a bigger move gets a bigger vote. Rule 1 allows it.
     - Another way to size it is to rank `|RET_1|` within the group that day. The day test gave +2.3 points for that, against +2.6 for own volatility.
  2. *Today's move against its group, sized:* (`RET_1` − the group's average) ÷ the strategy's own 20-day volatility of that gap.
     - It would replace feature 15, whose within-group rank put its middle at the group's median, not at 0.
     - It is the weaker of the two. It differs from today's call on 12% of rows and is right on only 48.6% of them. In the last third it scores 50.70%, below always 1.
  - Neither changes a call alone: accuracy counts every row once.
- **The switch is the one idea that adapts.** It follows momentum dying in a group, but late, and its evidence on dev is weak (t about 1). If it is used, the final re-pick on the latest 600 days (sealed block included) decides each group's call.
- **Expect change:** the edge is fading and differs by group.
