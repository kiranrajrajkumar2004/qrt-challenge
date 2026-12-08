"""Scoring for the QRT challenge: everything in CLAUDE.md "How results are scored", fold by fold, or
inside a picking window (window(): rule 3 and "Gates inside a picking window").

Only dev dates are read. Embargo and sealed lines are skipped by the CSV reader, so their returns,
signed volumes and targets are never parsed (rule 2; the embargo's last targets are sealed returns).

Conventions. DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it.
- Calls are 0 or 1 per row. A row is a +1 bet for call 1 and a -1 bet for call 0; it is right when
  the call equals (target > 0). A date is one TS label; its P&L is 2 x (accuracy on its rows - 0.5).
- Sharpe = mean / std of the daily P&L x sqrt(252) (DEFAULT: annualised); t = mean / std x sqrt(dates).
- A feature value x runs from 0 to 1 (NaN = no reading). Its vote is x - 0.5, flipped for reversal,
  and the call is 1 when the votes sum to 0 or more (the book's rule), so x = 0.5 or NaN calls 1.
- Buckets: top x >= 0.9, bottom x <= 0.1, middle the rest (DEFAULT: fixed cuts on the 0-1 scale).
- Scored rows and segments. A Dev scores the rows of its "segments": the four folds as loaded, or,
  in a window() view, the window's three 200-day blocks. Halves: folds 0-1 against folds 2-3; in a
  window its first 300 days against its last 300 (the dates' half column).
- Gates pool the scored segments, except direction, which must hold in every segment (every fold,
  or every block of a window).
  DEFAULT: "low correlation with always 1" is |corr| < 0.4 (the book's cap); a null passes at p < 0.05.
- 60/40 gate (features and pairs only: evaluate(..., balance_gate=True)): the share of 1 calls among
  the rows a strategy votes on is between 0.40 and 0.60, both ends included. DEFAULT: a row counts
  as voted on when its vote is not 0, so rows with no reading (NaN) or a reading of exactly 0.5 are
  left out, and a positive vote is a 1 call. A tie calls 1 in the solo test, but it moves no book
  call, and counting ties would put presets like f13pct_k5 (0.5 on a fifth of rows) near 60% by
  construction. For ready-made calls (a book), every scored row counts.
- Nulls. Cross-sectional: the target shuffled within each (TS, GROUP) cell, drawn exactly from the
  hypergeometric distribution (DEFAULT 10,000 draws, seed 0). Date-level (the same across a cell or a
  whole TS): every slide of whole dates along time by at least 20 days, wrapping round the scored
  window. p = (1 + nulls at or above the real mean P&L) / (1 + nulls).
- Deflated Sharpe: Bailey and Lopez de Prado (2014). PBO: combinatorially symmetric
  cross-validation, Bailey, Borwein, Lopez de Prado and Zhu (2017), 16 time blocks.
"""
from __future__ import annotations

import glob
import itertools
import os
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats as st

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDS = (0, 1, 2, 3)
EMBARGO_DAYS = 20          # rows less than 20 days apart share returns
ANNUAL = 252               # dates per year, for the annualised Sharpe
MOMENTUM, REVERSAL = "momentum", "reversal"
CORR_MAX = 0.4             # DEFAULT: "low correlation with always 1"
ALPHA = 0.05               # DEFAULT: a null passes at p below this
HALF_RATIO = 0.5           # the weaker half keeps at least this share of the stronger half's Sharpe
BALANCE = (0.40, 0.60)     # the 60/40 gate: share of 1 calls among the rows voted on
BUCKET_CUTS = (0.1, 0.9)   # DEFAULT: bottom x <= 0.1, top x >= 0.9
NULL_DRAWS, NULL_SEED = 10_000, 0
PBO_BLOCKS = 16


# ---------------------------------------------------------------- data

@dataclass
class Dev:
    """Dev rows, their labels and dates. Build with load_dev() or make_dev(); window() gives a view
    that scores a picking window instead of the four folds."""
    X: pd.DataFrame       # one row per dev row: raw columns plus date, time (and fold, as loaded)
    target: np.ndarray    # next-day return
    dates: pd.DataFrame   # one row per TS, sorted by time: TS, time, fold (the segment; -1 = not scored), half

    def __post_init__(self):
        if "half" not in self.dates:                      # folds 0-1 against folds 2-3
            f = self.dates["fold"].to_numpy()
            self.dates = self.dates.assign(half=np.where(f < 0, -1, (f >= 2).astype(int)))
        self.y = (self.target > 0).astype(np.int8)       # 1 if target > 0, else 0
        self.date = self.X["date"].to_numpy()             # row -> position in dates
        self.group = self.X["GROUP"].to_numpy()
        self.fold = self.dates["fold"].to_numpy()[self.date]   # each row's segment: its fold, or its window block
        self.in_folds = self.fold >= 0                    # the scored rows
        self.segments = tuple(int(f) for f in np.unique(self.dates["fold"]) if f >= 0)


def make_dev(X, target, order):
    """Attach date position, time and fold to each row. order: one row per TS with TS, time, fold."""
    dates = (order.loc[order["TS"].isin(X["TS"].unique()), ["TS", "time", "fold"]]
             .sort_values(["time", "TS"]).reset_index(drop=True))
    pos = pd.Series(np.arange(len(dates)), index=dates["TS"])
    X = X.reset_index(drop=True).copy()
    X["date"] = X["TS"].map(pos).to_numpy()
    X["time"] = dates["time"].to_numpy()[X["date"]]
    X["fold"] = dates["fold"].to_numpy()[X["date"]]
    return Dev(X=X, target=np.asarray(target, dtype=float), dates=dates)


def load_dev(folder=HERE, order_csv="qrt_date_order.csv"):
    """Read the dev rows only. Embargo and sealed lines are skipped unparsed (rule 2)."""
    x_path = glob.glob(os.path.join(folder, "X_train*.csv"))[0]
    y_path = glob.glob(os.path.join(folder, "y_train*.csv"))[0]
    order = pd.read_csv(os.path.join(folder, order_csv))
    block_of = order.set_index("TS")["block"]
    ids = pd.read_csv(x_path, usecols=["ROW_ID", "TS"])
    y_ids = pd.read_csv(y_path, usecols=["ROW_ID"])["ROW_ID"].to_numpy()
    if not np.array_equal(ids["ROW_ID"].to_numpy(), y_ids):
        raise ValueError("X_train and y_train rows are not in the same order")
    block = ids["TS"].map(block_of)
    if block.isna().any():
        raise ValueError("some TS labels are missing from the date order file")
    skip = set((np.flatnonzero((block != "dev").to_numpy()) + 1).tolist())   # +1: header line
    X = pd.read_csv(x_path, skiprows=lambda i: i in skip)
    y = pd.read_csv(y_path, skiprows=lambda i: i in skip)
    if not (np.array_equal(X["ROW_ID"].to_numpy(), y["ROW_ID"].to_numpy())
            and X["TS"].map(block_of).eq("dev").all()):
        raise ValueError("the dev rows of X_train and y_train did not line up")
    return make_dev(X, y["target"].to_numpy(), order)


def train_rows(dev, fold):
    """Rows a fold's model may train on: dev dates before the fold's first time minus 20."""
    start = dev.dates.loc[dev.dates["fold"] == fold, "time"].min()
    return dev.X["time"].to_numpy() < start - EMBARGO_DAYS


def window(dev, lo, hi, blocks=3):
    """A view of dev that scores a picking window: the dates with lo <= time <= hi, cut by time into
    `blocks` equal blocks (they take the folds' place: one direction in every block) and two equal
    halves. Every other date is outside (-1) and never scored. X and the targets are shared, not copied."""
    d = dev.dates[["TS", "time"]].copy()
    t = d["time"].to_numpy()
    inside = (t >= lo) & (t <= hi)
    span = hi - lo + 1
    d["fold"] = np.where(inside, (t - lo) * blocks // span, -1)
    d["half"] = np.where(inside, (t - lo) * 2 // span, -1)
    return Dev(X=dev.X, target=dev.target, dates=d)


# ---------------------------------------------------------------- votes and calls

def vote(x, direction):
    """A member's vote: x - 0.5, flipped for reversal. No reading (NaN) votes 0."""
    if direction not in (MOMENTUM, REVERSAL):
        raise ValueError(f"direction must be {MOMENTUM!r} or {REVERSAL!r}")
    v = np.nan_to_num(np.asarray(x, dtype=float) - 0.5, nan=0.0)
    return v if direction == MOMENTUM else -v


def book_calls(votes):
    """The book's call: 1 if the votes sum to 0 or more, else 0."""
    return (np.sum(votes, axis=0) >= 0).astype(np.int8)


def feature_calls(x, direction):
    """A single feature calls 1 above its middle and 0 below, flipped for reversal; a tie calls 1."""
    return book_calls([vote(x, direction)])


# ---------------------------------------------------------------- daily P&L and fold tables

def _rows(dev, mask):
    """Scored rows: the four folds, optionally narrowed by a mask (for example one GROUP)."""
    return dev.in_folds if mask is None else dev.in_folds & np.asarray(mask, dtype=bool)


def _mean(a):
    return float(np.mean(a)) if len(a) else np.nan


def daily(dev, calls, mask=None):
    """One row per scored date, in time order: rows, the calls' P&L and always 1's P&L."""
    m = _rows(dev, mask)
    d, y = dev.date[m], dev.y[m]
    right = np.asarray(calls)[m] == y
    n = np.bincount(d, minlength=len(dev.dates))
    hits = np.bincount(d, weights=right, minlength=len(dev.dates))
    ones = np.bincount(d, weights=y, minlength=len(dev.dates))
    keep = n > 0
    out = dev.dates.loc[keep, ["TS", "time", "fold", "half"]].copy()
    out["rows"] = n[keep]
    out["pnl"] = 2 * (hits[keep] / n[keep] - 0.5)
    out["always1"] = 2 * (ones[keep] / n[keep] - 0.5)
    return out


def sharpe_per_date(p):
    """Mean / std of a daily series, not annualised."""
    p = np.asarray(p, dtype=float)
    if len(p) < 2:
        return np.nan
    sd = p.std(ddof=1)
    return p.mean() / sd if sd > 0 else np.nan


def stats(p):
    """Mean, annualised Sharpe and t of a daily P&L series."""
    sr = sharpe_per_date(p)
    return {"dates": len(p), "mean": _mean(p), "sharpe": sr * np.sqrt(ANNUAL), "t": sr * np.sqrt(len(p))}


def _corr(a, b):
    if len(a) < 2 or np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def fold_table(dev, calls, mask=None):
    """Per fold (or window block) and pooled ("all"): accuracy; mean, Sharpe and t of the daily P&L;
    always 1 on the same dates; the excess over always 1; correlation with always 1; and how each
    call does."""
    m = _rows(dev, mask)
    c, y, f = np.asarray(calls)[m], dev.y[m], dev.fold[m]
    dl = daily(dev, calls, mask)
    dfold = dl["fold"].to_numpy()
    out = []
    for fold in (*dev.segments, "all"):
        rm = np.ones(len(y), bool) if fold == "all" else f == fold
        dm = np.ones(len(dl), bool) if fold == "all" else dfold == fold
        cc, yy = c[rm], y[rm]
        p, a = dl["pnl"].to_numpy()[dm], dl["always1"].to_numpy()[dm]
        s, s1, se = stats(p), stats(a), stats(p - a)
        out.append({
            "fold": fold, "dates": s["dates"], "rows": int(rm.sum()),
            "accuracy": _mean(cc == yy),
            "mean": s["mean"], "sharpe": s["sharpe"], "t": s["t"],
            "always1_mean": s1["mean"], "always1_sharpe": s1["sharpe"], "always1_t": s1["t"],
            "excess_mean": se["mean"], "excess_t": se["t"],
            "corr_always1": _corr(p, a),
            "share_1": _mean(cc),
            "acc_1": _mean(yy[cc == 1]),           # 1 calls that were right
            "acc_0": _mean(1 - yy[cc == 0]),       # 0 calls that were right
            "base_1": _mean(yy),                   # share of rows with target > 0
        })
    return pd.DataFrame(out)


def bucket_table(dev, x, calls, mask=None, cuts=BUCKET_CUTS):
    """Accuracy of the calls in the feature's bottom, middle and top readings, per fold and pooled."""
    m = _rows(dev, mask)
    xv, c, y, f = np.asarray(x, dtype=float)[m], np.asarray(calls)[m], dev.y[m], dev.fold[m]
    lo, hi = cuts
    bucket = np.where(xv >= hi, "top", np.where(xv <= lo, "bottom", "middle"))   # NaN -> middle
    out = []
    for fold in (*dev.segments, "all"):
        fm = np.ones(len(y), bool) if fold == "all" else f == fold
        for b in ("bottom", "middle", "top"):
            bm = fm & (bucket == b)
            out.append({"fold": fold, "bucket": b, "rows": int(bm.sum()),
                        "share": bm.sum() / max(fm.sum(), 1),
                        "accuracy": _mean(c[bm] == y[bm]), "base_1": _mean(y[bm])})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- nulls

def _same_within(keys, values):
    return bool(pd.Series(values).groupby(keys).nunique(dropna=False).max() <= 1)


def is_date_level(dev, x, mask=None):
    """True if x is the same on every row of each (TS, GROUP) cell (so it also covers a whole TS)."""
    m = _rows(dev, mask)
    return _same_within(dev.date[m] * 16 + dev.group[m], np.asarray(x, dtype=float)[m])


def null_shuffle(dev, calls, mask=None, draws=NULL_DRAWS, seed=NULL_SEED, chunk=500):
    """Cross-sectional null: shuffle the target within each (TS, GROUP) cell, keep the calls.

    Exact and fast: in a cell of n rows with K targets above 0 and M calls of 1, the right calls
    after a shuffle are 2X + n - M - K, where X ~ Hypergeometric(K up, n - K down, M drawn).
    Returns p, the real mean daily P&L and the null means."""
    m = _rows(dev, mask)
    d, y, c = dev.date[m].astype(np.int64), dev.y[m].astype(np.int64), np.asarray(calls)[m].astype(np.int64)
    _, gi = np.unique(dev.group[m], return_inverse=True)
    cells, inv = np.unique(d * 16 + gi, return_inverse=True)    # sorted: grouped by date in time order
    n = np.bincount(inv).astype(np.int64)
    K = np.bincount(inv, weights=y).astype(np.int64)
    M = np.bincount(inv, weights=c).astype(np.int64)
    right = np.bincount(inv, weights=(c == y)).astype(np.int64)
    cell_date = cells // 16
    starts = np.flatnonzero(np.r_[True, cell_date[1:] != cell_date[:-1]])
    n_date = np.add.reduceat(n, starts)
    real = float(np.mean(2 * (np.add.reduceat(right, starts) / n_date - 0.5)))
    rng = np.random.default_rng(seed)
    null = np.empty(draws)
    for i in range(0, draws, chunk):
        k = min(chunk, draws - i)
        X = rng.hypergeometric(K, n - K, M, size=(k, len(n)))
        hits = np.add.reduceat(2 * X + (n - M - K), starts, axis=1)
        null[i:i + k] = np.mean(2 * (hits / n_date - 0.5), axis=1)
    p = (1 + np.sum(null >= real - 1e-12)) / (1 + draws)
    return {"p": float(p), "real": real, "null": null}


def null_slide(dev, x, direction, mask=None, min_days=EMBARGO_DAYS):
    """Date-level null: slide whole dates along time by at least min_days, wrapping round the
    scored window, so each date's reading meets another date's targets. For features that are the
    same across each (TS, GROUP) cell. A group missing on the source date gives no reading (call 1).
    Returns p, the real mean daily P&L, the null means and the slides used (in dates)."""
    m = _rows(dev, mask)
    d, g, y, xv = dev.date[m], dev.group[m], dev.y[m], np.asarray(x, dtype=float)[m]
    ud, di = np.unique(d, return_inverse=True)                  # scored dates, in time order
    _, gi = np.unique(g, return_inverse=True)
    N = np.zeros((len(ud), gi.max() + 1))
    K = np.zeros_like(N)
    V = np.full_like(N, np.nan)
    np.add.at(N, (di, gi), 1)
    np.add.at(K, (di, gi), y)
    V[di, gi] = xv
    if _same_within(d, xv):                                     # one value per TS: carry it to every group
        per_date = np.full(len(ud), np.nan)
        per_date[di] = xv
        V = np.where(np.isnan(V), per_date[:, None], V)

    def mean_pnl(values):
        right = np.where(feature_calls(values, direction) == 1, K, N - K).sum(axis=1)
        return float(np.mean(2 * (right / N.sum(axis=1) - 0.5)))

    real = mean_pnl(V)
    T = dev.dates["time"].to_numpy()[ud]
    W = T.max() - T.min() + 1
    null, shifts = [], []
    for s in range(1, len(ud)):
        gap = (T - np.roll(T, s)) % W                           # days from source date to target date
        if np.minimum(gap, W - gap).min() < min_days:
            continue
        null.append(mean_pnl(np.roll(V, s, axis=0)))
        shifts.append(s)
    null = np.array(null)
    p = (1 + np.sum(null >= real - 1e-12)) / (1 + len(null))
    return {"p": float(p), "real": real, "null": null, "shifts": np.array(shifts)}


# ---------------------------------------------------------------- halves and gates

def halves(dl, ratio=HALF_RATIO):
    """First half against second half: both Sharpes positive, the weaker at least ratio x the stronger.
    The halves are the daily table's half column (folds 0-1 against 2-3; a window's first 300 days
    against its last 300); a table without it splits folds 0-1 from folds 2-3. The keys keep their
    fold names: half_01 is the first half, half_23 the second."""
    if "half" in dl:
        h = dl["half"].to_numpy()
    else:
        f = dl["fold"]
        h = np.where(f.isin([0, 1]), 0, np.where(f.isin([2, 3]), 1, -1))
    a = stats(dl.loc[h == 0, "pnl"].to_numpy())["sharpe"]
    b = stats(dl.loc[h == 1, "pnl"].to_numpy())["sharpe"]
    ok = a > 0 and b > 0 and min(a, b) >= ratio * max(a, b)
    return {"half_01_sharpe": a, "half_23_sharpe": b, "gate_halves": bool(ok)}


def balance(dev, x=None, direction=MOMENTUM, calls=None, mask=None):
    """The 60/40 reading: the share of 1 calls among the rows a strategy votes on. A feature votes on
    the rows where its vote is not 0 (a reading other than 0.5), and a positive vote is a 1 call;
    ready-made calls count every scored row."""
    m = _rows(dev, mask)
    if x is None:
        return _mean(np.asarray(calls)[m] == 1)
    v = vote(np.asarray(x, dtype=float)[m], direction)
    return _mean(v[v != 0] > 0)


def gates(table, null_p, halves_result, corr_max=CORR_MAX, alpha=ALPHA, balance_share=None):
    """The pass/fail gates for one direction of one strategy. NaN never passes. With balance_share
    (features and pairs), the 60/40 gate joins them."""
    per_fold = table[table["fold"] != "all"]
    pooled = table.set_index("fold").loc["all"]
    g = {
        "gate_direction": bool((per_fold["mean"] > 0).all()),             # this direction wins in every fold (block)
        "gate_zero_calls_right": bool(pooled["acc_0"] > 0.5),
        "gate_ones_beat_base": bool(pooled["acc_1"] > pooled["base_1"]),
        "gate_zeros_beat_base": bool(pooled["acc_0"] > 1 - pooled["base_1"]),
        "gate_low_beta": bool(abs(pooled["corr_always1"]) < corr_max),
        "gate_null": bool(null_p < alpha),
        "gate_halves": halves_result["gate_halves"],
    }
    if balance_share is not None:
        g["gate_balance"] = bool(BALANCE[0] <= balance_share <= BALANCE[1])
    g["gates_passed"] = int(sum(g.values()))
    g["gates_total"] = len(g) - 1
    return g


def evaluate(dev, x=None, direction=MOMENTUM, calls=None, mask=None, draws=NULL_DRAWS, balance_gate=False):
    """Everything for one strategy: fold table, buckets (when x is given), daily P&L, the right
    null, halves and gates. Give a feature (x, direction) or ready-made calls. balance_gate adds the
    60/40 gate (features and pairs); the balance share is reported either way."""
    if calls is None:
        calls = feature_calls(x, direction)
    calls = np.asarray(calls, dtype=np.int8)
    table = fold_table(dev, calls, mask)
    dl = daily(dev, calls, mask)
    nx, ndir = (x, direction) if x is not None else (calls.astype(float), MOMENTUM)
    if is_date_level(dev, nx, mask):
        kind, nres = "slide", null_slide(dev, nx, ndir, mask)
    else:
        kind, nres = "shuffle", null_shuffle(dev, calls, mask, draws=draws)
    hv = halves(dl)
    bal = balance(dev, x, direction, calls, mask)
    pooled = table.set_index("fold").loc["all"]
    summary = {
        "accuracy": pooled["accuracy"], "mean": pooled["mean"], "sharpe": pooled["sharpe"],
        "t": pooled["t"], "always1_sharpe": pooled["always1_sharpe"],
        "excess_mean": pooled["excess_mean"], "excess_t": pooled["excess_t"],
        "corr_always1": pooled["corr_always1"], "share_1": pooled["share_1"],
        "acc_1": pooled["acc_1"], "acc_0": pooled["acc_0"], "base_1": pooled["base_1"],
        "balance": bal, "null": kind, "null_p": nres["p"], "null_draws": len(nres["null"]),
        **hv, **gates(table, nres["p"], hv, balance_share=bal if balance_gate else None),
    }
    buckets = bucket_table(dev, x, calls, mask) if x is not None else None
    return {"folds": table, "daily": dl, "buckets": buckets, "summary": summary}


def floor_pick(values, lookbacks=None):
    """Pick a lookback on the floor, never the peak: each lookback scores the minimum over itself
    and its neighbours, and the best floor wins (the shorter lookback on a tie).
    values: {lookback: metric}. Returns (pick, {lookback: floor})."""
    ks = list(lookbacks) if lookbacks is not None else sorted(values)
    clean = {k: (-np.inf if pd.isna(values[k]) else values[k]) for k in ks}
    floors = {k: min(clean[j] for j in ks[max(0, i - 1):i + 2]) for i, k in enumerate(ks)}
    return max(ks, key=lambda k: floors[k]), floors


def break_it(dev, members, mask=None, draws=NULL_DRAWS):
    """Remove the book's strongest member (best pooled Sharpe on its own) and score the rest.
    members: {name: (x, direction)}. Returns the removed name and the rest's summary and gates."""
    solo = {name: fold_table(dev, feature_calls(x, d), mask).set_index("fold").loc["all", "sharpe"]
            for name, (x, d) in members.items()}
    strongest = max(solo, key=lambda k: -np.inf if pd.isna(solo[k]) else solo[k])
    rest = [vote(x, d) for name, (x, d) in members.items() if name != strongest]
    if not rest:
        return {"removed": strongest, "members_left": 0}
    res = evaluate(dev, calls=book_calls(rest), mask=mask, draws=draws)
    return {"removed": strongest, "members_left": len(rest), **res["summary"]}


# ---------------------------------------------------------------- multiple testing

def deflated_sharpe(pnl, trial_sharpes):
    """Deflated Sharpe ratio: the probability that the chosen try's true Sharpe beats the best of
    len(trial_sharpes) tries with no skill. Sharpes are per date (not annualised); trial_sharpes
    holds every try's Sharpe, the chosen one included. Returns (DSR, the Sharpe to beat)."""
    p = np.asarray(pnl, dtype=float)
    sr, n = sharpe_per_date(p), len(trial_sharpes)
    sr0 = 0.0
    if n > 1:
        euler = 0.5772156649015329
        sr0 = float(np.sqrt(np.var(trial_sharpes, ddof=1))
                    * ((1 - euler) * st.norm.ppf(1 - 1 / n) + euler * st.norm.ppf(1 - 1 / (n * np.e))))
    skew, kurt = st.skew(p), st.kurtosis(p, fisher=False)
    denom = np.sqrt(max(1 - skew * sr + (kurt - 1) / 4 * sr ** 2, 1e-12))
    return float(st.norm.cdf((sr - sr0) * np.sqrt(len(p) - 1) / denom)), sr0


def pbo(pnl_matrix, blocks=PBO_BLOCKS):
    """Probability of backtest overfitting. pnl_matrix: dates in time order x tries. Splits the dates
    into equal time blocks; for every half of the blocks, picks the try with the best in-sample
    Sharpe and checks where it ranks out of sample. PBO = share of splits where it lands at or
    below the out-of-sample median."""
    P = np.asarray(pnl_matrix, dtype=float)
    if P.ndim != 2 or P.shape[1] < 2:
        return np.nan
    parts = np.array_split(np.arange(len(P)), blocks)
    S = np.array([P[i].sum(axis=0) for i in parts])
    Q = np.array([(P[i] ** 2).sum(axis=0) for i in parts])
    cnt = np.array([len(i) for i in parts], dtype=float)
    combos = np.array(list(itertools.combinations(range(blocks), blocks // 2)))
    A = np.zeros((len(combos), blocks))
    A[np.arange(len(combos))[:, None], combos] = 1

    def sharpes(sel):
        c = (sel @ cnt)[:, None]
        mean = (sel @ S) / c
        var = ((sel @ Q) - c * mean ** 2) / (c - 1)
        return mean / np.sqrt(np.maximum(var, 1e-300))

    ins, oos = sharpes(A), sharpes(1 - A)
    best = oos[np.arange(len(combos)), ins.argmax(axis=1)][:, None]
    rank = (oos < best).sum(axis=1) + 0.5 * ((oos == best).sum(axis=1) - 1) + 1    # 1 = worst
    w = rank / (P.shape[1] + 1)
    return float(np.mean(np.log(w / (1 - w)) <= 0))
