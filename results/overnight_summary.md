# Overnight run, Mon 7 Dec (finished 23:55)

## What ran
- All on the dev folds. Sealed block closed. Nothing committed or pushed.
- **Step 2:** built the 21 features and tested every one alone: 570 tries, 4 min.
- **Step 3:** pairs P1–P5 and the sweep: 1,825 tries, 2 min.
- **Step 4, draft only:** the book, its checks, and 4 versions to compare. Nothing frozen, no pick rule.
- 31 tests pass (scoring, features, pairs, book).
- Everything after this needs your decisions, so I stopped there instead of guessing.

## Step 2: features alone
- **One real signal:** own momentum. If an allocation went up today, it tends to go up tomorrow.
- **Best:** the streak (12), which always calls the same way as `sign(RET_1)`: 51.18%, Sharpe 2.58. No feature alone beats it.
- **Pass all 7 gates:**
  - All groups: 8 of 20.
  - Group 4: 7.
  - Group 3: 1 (other groups today, 7).
  - Groups 1 and 2: none.
- **Group 1** has the strongest momentum (52.4%), but it fails the halves gate: the effect is much stronger in folds 2–3.
- **Group 2:** nothing beats always 1.
- **Deflated Sharpe is tiny everywhere:** with 570 tries the bar is Sharpe 3.7.

## Step 3: pairs
- **P1–P5:** none join.
  - P1 is backwards: allocations that lead their group keep leading.
  - P4 is backwards: group momentum is stronger in wild stretches, not calm ones.
- **Sweep:** 2 of 1,800 join.
  - **Up-day count (20 days), high-turnover allocations, all groups:** Sharpe 3.74. But it leans on always 1 (excess t 1.1).
  - **Group's 5-day min-max position, when recent group volatility is high, group 1:** Sharpe 5.22. It votes on only 29% of group 1's rows, and it sits only a little above the best fake (4.68).

## Step 4 draft: the book
- **Members:** 5 of 18 candidates joined.
- **Score:** 51.74% (always 1: 50.74%; `sign(RET_1)`: 51.18%). Sharpe 4.00.
- **Checks:** all 7 gates, halves and break-it (Sharpe 3.62 without its strongest member) pass.
- **Caution:**
  - It was chosen on the same folds it's scored on.
  - Its edge over always 1 is small in folds 0–1 (t 0.5 and 0.3) and strong in folds 2–3 (t 2.2 and 2.6).

| Version | Fold accuracy | Sharpe |
| --- | --- | --- |
| Draft book | 51.74% | 4.00 |
| Without the pairs | 51.57% | 3.31 |
| Shared members only | 51.20% | 3.00 |
| `sign(RET_1)` alone | 51.18% | 2.58 |

## Choices I made where CLAUDE.md is open (marked DEFAULT in the code)
- **Features:**
  - "Today" returns (1, 7, and 8 at k = 1) are divided by their own 20-day volatility, not demeaned.
  - Feature 19 is demeaned, because group flow sits above 0 on most days.
  - Percentiles are mid-ranks.
- **Pairs:**
  - "Fades" means the feature stays silent, not that it votes reversal.
  - A pair's P&L counts only the rows where it votes.
  - The fake test compares against the best fake over the same number of tries, using 1,000 draws, and passes at p < 0.05.
- **Book:**
  - Candidates are ranked by their own Sharpe, so the group 1 pair went in first.
  - One pass through the list.

## What I need from you
1. OK or change the choices above. Re-running steps 2–4 takes about 10 minutes.
2. The pick rule (at most 4 versions) and the freeze (step 4).
3. Should I commit and push tonight's work? The files are new, and CLAUDE.md is untouched.

Details: `results/solo_report.md`, `results/pairs_report.md`, `results/book_draft_report.md`.
