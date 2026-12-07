"""Rebuild the time order of QRT's shuffled training dates and cut a walk-forward split.

Each row holds a strategy's last 20 daily returns, so a row on day t+1 repeats
RET_1..RET_19 of the same strategy's row on day t as RET_2..RET_20. Matching those
overlaps links every date to its previous date. No targets are read.

Usage: python qrt_order_split.py <folder with X_train*.csv> <output csv>
"""
import sys, glob, os
import numpy as np, pandas as pd

SEALED_DAYS = 450      # latest stretch of the timeline, kept closed until the rules are frozen
EMBARGO = 20           # a 20-day window means rows less than 20 days apart share returns
N_FOLDS, FOLD_DAYS = 4, 200   # walk-forward validation blocks at the end of dev

folder, out_csv = sys.argv[1], sys.argv[2]
R = [f'RET_{i}' for i in range(1, 21)]
X = pd.read_csv(glob.glob(os.path.join(folder, 'X_train*.csv'))[0], usecols=['TS', 'ALLOCATION', 'GROUP'] + R)
dates = np.array(sorted(X.TS.unique())); di = {t: i for i, t in enumerate(dates)}; ND = len(dates)

def zrows(M):
    return (M - M.mean(1, keepdims=True)) / (M.std(1, keepdims=True) + 1e-12)

# 1. Votes: V[p, c] = number of strategies whose row on date c continues their row on date p.
V = np.zeros((ND, ND), dtype=np.int32)
for _, g in X.dropna(subset=R).groupby('ALLOCATION'):
    newer = zrows(g[R[1:]].values)          # RET_2..RET_20 of each row
    older = zrows(g[R[:-1]].values)         # RET_1..RET_19 of each candidate previous row
    C = newer @ older.T / 19
    np.fill_diagonal(C, -np.inf)
    j, best = C.argmax(1), C.max(1)
    cur = g.TS.map(di).values
    ok = best > 0.95
    np.add.at(V, (cur[j][ok], cur[ok]), 1)

# 2. Each date's previous date = the one most strategies vote for; strongest claims win ties.
votes = V.max(0)
prev = np.where(votes >= 2, V.argmax(0), -1)
nxt = {}
for c in np.argsort(-votes):
    if prev[c] >= 0 and prev[c] not in nxt:
        nxt[prev[c]] = c

# 3. Runs: unbroken chains of dates.
has_prev = set(nxt.values())
runs = []
for h in range(ND):
    if h in has_prev:
        continue
    run, seen = [h], {h}
    while run[-1] in nxt and nxt[run[-1]] not in seen:
        run.append(nxt[run[-1]]); seen.add(run[-1])
    runs.append(run)
run_of = {d: k for k, r in enumerate(runs) for d in r}
pos_of = {d: i for r in runs for i, d in enumerate(r)}

# 4. Runs break where the groups disagree on the previous date. A run's first date still
#    points into the run it continues from, so place each run in time after that point.
t = {}
parent = {}
for k, r in enumerate(runs):
    if len(r) > 1 and V[:, r[0]].max() >= 2:
        parent[k] = run_of[V[:, r[0]].argmax()]
roots = [k for k, r in enumerate(runs) if len(r) > 1 and k not in parent]
start = max(roots, key=lambda k: len(runs[k]))       # the run nothing leads into
todo, placed = [(start, 0)], set()
while todo:
    k, t0 = todo.pop()
    placed.add(k)
    for i, dd in enumerate(runs[k]):
        t[dd] = t0 + i
    for child, par in parent.items():
        if par == k and child not in placed:
            todo.append((child, t0 + pos_of[V[:, runs[child][0]].argmax()] + 1))
for dd in range(ND):                                   # loose dates: one step after their best previous date
    if dd not in t and V[:, dd].max() >= 2 and V[:, dd].argmax() in t:
        t[dd] = t[V[:, dd].argmax()] + 1

order = pd.DataFrame({'TS': dates, 'time': [t.get(i, np.nan) for i in range(ND)],
                      'run': [run_of[i] for i in range(ND)], 'pos_in_run': [pos_of[i] for i in range(ND)]})
alive = X.groupby('TS').size(); groups = X.groupby('TS').GROUP.nunique()
order['allocations'] = order.TS.map(alive).values; order['groups'] = order.TS.map(groups).values

# 5. Split by time: dev | embargo | sealed, and walk-forward folds inside dev.
T = order.time.max()
sealed_from = T - SEALED_DAYS + 1
order['block'] = np.where(order.time.isna(), 'unplaced',
                 np.where(order.time >= sealed_from, 'sealed',
                 np.where(order.time >= sealed_from - EMBARGO, 'embargo', 'dev')))
dev_end = sealed_from - EMBARGO
order['fold'] = -1
for f in range(N_FOLDS):
    lo = dev_end - (N_FOLDS - f) * FOLD_DAYS
    order.loc[(order.block == 'dev') & (order.time >= lo) & (order.time < lo + FOLD_DAYS), 'fold'] = f
# fold f validates on its block and trains on dev dates with time < block start - EMBARGO
order.to_csv(out_csv, index=False)

print(f'{ND} dates -> {len(runs)} runs; placed {order.time.notna().sum()}, timeline length {int(T) + 1} days')
print('run order:', ' -> '.join(f'{k}({len(runs[k])})' for k in sorted({run_of[d] for d in t}, key=lambda k: min(t[d] for d in runs[k] if d in t)) if len(runs[k]) > 1))
s = order.groupby('block').agg(dates=('TS', 'size'), rows=('allocations', 'sum'), mean_allocations=('allocations', 'mean'), all_four_groups=('groups', lambda x: (x == 4).mean()))
print(s.round(2).to_string())
f = order[order.fold >= 0].groupby('fold').agg(dates=('TS', 'size'), time_from=('time', 'min'), time_to=('time', 'max'), mean_allocations=('allocations', 'mean'))
print(f.to_string())
