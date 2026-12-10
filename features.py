"""Features 1-21 of CLAUDE.md (confirmed by Kiran 7 Dec) in compute(), features 23-37 (added 9 and 10 Dec) in
compute_new(), and the report-day conditioners 38 and 39 (added 10 Dec) in compute_report(), each a number from
0 to 1. compute() is unchanged since the 8 Dec walk-forward, so its runs repeat exactly; compute_all() gives all
three.

Rule 1: a value uses only the row's own 20 days (returns and signed volumes), its
MEDIAN_DAILY_TURNOVER and GROUP, and the other rows on the same TS. Nothing from other dates and
nothing estimated from training data: compute(X) never sees a target, and test_features.py checks
that dropping other dates leaves every value unchanged.

Conventions. DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it.
- Lookbacks k: 3, 5, 10, 20. Presets (4, 13) use 5, 10, 20; market (8) adds k = 1; the volatility
  conditioners (6, 14) use 3, 5, 10 (k below 20). "Today" is RET_1.
- Standard deviations use ddof 1 and skip missing values. A value needs two readings and a
  non-zero spread, else it is missing (NaN: no reading, no vote).
- Percentile ranks are mid-ranks, (rank - 0.5) / n with ties averaged, so the middle is 0.5
  (DEFAULT). Within the 20-day window n counts today too ("today included").
- Bell curve: Phi, the normal CDF, so 0 becomes 0.5.
  * "Today" returns (1, 7, 8 at k = 1) are divided by their own volatility over the 20-day window
    and not demeaned (DEFAULT): Phi(today / sd of the 20 days), so a flat day is 0.5 and an up day
    is above it.
  * k-day means (2, 8, 10) are t-stats: the mean over k days / the sd over the same k days x sqrt(k).
  * z-scores (4z, 13z, 18, 19) are demeaned against their window, today included. 19 is demeaned
    too (DEFAULT): a group's signed volume sits above 0 on most days, so over its volatility alone
    it averaged 0.84 on dev and would call 1 almost everywhere (checked before any result was seen).
- Min-max position (4mm, 13mm): the cumulative sum of the k returns, oldest first, starting from 0
  (k + 1 levels); today's level placed between the path's lowest and highest (DEFAULT).
- Volatility ratios (6, 14): r = sd over k days / sd over the 20 days, shown as r / (1 + r), so 0.5
  means "as volatile as the 20 days" (DEFAULT; a conditioner only uses its half).
- 7 pools the other groups' rows (DEFAULT). 18 is SIGNED_VOLUME_2 against SIGNED_VOLUME_2..(k+1),
  capped at SIGNED_VOLUME_20; 19 is the group's mean SIGNED_VOLUME_2 against the group's means on
  days 2..20 (SIGNED_VOLUME_1 is about 74% missing).
- Streak (12): consecutive days with RET_1's sign, ending at a sign change, a zero or a missing day.
- Turnover (20) ranks log(MEDIAN_DAILY_TURNOVER) within the group on the same TS.

Feature 22, follow-through (rule 1's one exception, 8 Dec), is not in compute(): it needs targets.
follow_through(X, target, rows) measures it on a picking window's rows only and reads no other
target. Its row value ranks the allocation's trait within its group on the same TS, like turnover.
follow_through_blocks (fix 1) gives each window block 22 measured on the window's other blocks.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import ndtr                # the standard normal CDF

RET = [f"RET_{i}" for i in range(1, 21)]
SVOL = [f"SIGNED_VOLUME_{i}" for i in range(1, 21)]
KS = (3, 5, 10, 20)
KS_PRESET = (5, 10, 20)
KS_MARKET = (1, 3, 5, 10, 20)
KS_VOL = (3, 5, 10)
CONDITIONERS = (5, 6, 14, 17, 20)      # in compute(); 22 (follow-through) comes from follow_through()
NEW_CONDITIONERS = (25, 26, 31, 37)    # in compute_new()
REPORT_CONDITIONERS = (38, 39)         # in compute_report()
REPORT_DAY_SHARE = 0.5                 # a report day: more than half the date's rows have SIGNED_VOLUME_1
SHAPE_MIN_DAYS = 10                    # 36 and 37 need at least 10 of the 20 days
FT_PRIOR_ROWS = 600                    # follow-through's pull toward its group: (n own + 600 group) / (n + 600)
FT_MIN_ROWS = 3                        # DEFAULT: fewer window rows (or no spread) -> the group's value


# ---------------------------------------------------------------- row-wise helpers (one row per line)

def _mean_sd(M):
    """Row means and sample sds (ddof 1), skipping NaN. sd is NaN below 2 readings or at zero spread."""
    ok = ~np.isnan(M)
    n = ok.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(ok, M, 0.0).sum(axis=1) / n
        dev = np.where(ok, M - mean[:, None], 0.0)
        sd = np.sqrt((dev * dev).sum(axis=1) / (n - 1))
    mean = np.where(n >= 1, mean, np.nan)
    sd = np.where((n >= 2) & (sd > 0), sd, np.nan)
    return mean, sd, n


def _bell_today(M):
    """Phi(first column / sd of all columns): a day's value over its own volatility, not demeaned."""
    _, sd, _ = _mean_sd(M)
    with np.errstate(invalid="ignore"):
        return ndtr(M[:, 0] / sd)


def _bell_tstat(M):
    """Phi(mean / sd x sqrt(n)) over the columns of M (n = readings)."""
    mean, sd, n = _mean_sd(M)
    with np.errstate(invalid="ignore"):
        return ndtr(mean / sd * np.sqrt(n))


def _bell_z(M):
    """Phi(z-score of the first column against all columns, itself included)."""
    mean, sd, _ = _mean_sd(M)
    with np.errstate(invalid="ignore"):
        return ndtr((M[:, 0] - mean) / sd)


def _window_pct(M):
    """Mid-rank percentile of the first column among all columns (itself included)."""
    v = M[:, :1]
    less = (M < v).sum(axis=1)
    equal = (M == v).sum(axis=1)                       # counts itself; NaN never compares equal
    n = (~np.isnan(M)).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = (less + (equal + 1) / 2 - 0.5) / n
    return np.where(np.isnan(M[:, 0]) | (n < 2), np.nan, out)


def _minmax_pos(M):
    """Where today's cumulative level sits between the lowest and highest level of the path over the
    columns of M (newest first). The path starts at 0 and adds the returns oldest first."""
    W = np.nan_to_num(M[:, ::-1])
    L = np.concatenate([np.zeros((len(W), 1)), np.cumsum(W, axis=1)], axis=1)
    lo, hi = L.min(axis=1), L.max(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        pos = (L[:, -1] - lo) / (hi - lo)
    return np.where((hi > lo) & ~np.isnan(M[:, 0]), pos, np.nan)


def _vol_ratio(M, k):
    """sd over the first k columns / sd over all columns, as r / (1 + r)."""
    _, sk, _ = _mean_sd(M[:, :k])
    _, s20, _ = _mean_sd(M)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = sk / s20
    return r / (1 + r)


def _up_share(M):
    """Share of positive readings among the readings present."""
    ok = ~np.isnan(M)
    n = ok.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, (np.where(ok, M, 0) > 0).sum(axis=1) / n, np.nan)


def _streak(M):
    """Signed count of consecutive days with today's sign (up positive, down negative), / 40 + 0.5."""
    s = np.sign(M)
    s0 = s[:, :1]
    same = (s == s0) & (s0 != 0)                       # NaN and zero never match
    run = np.cumprod(same, axis=1).sum(axis=1)
    out = s0[:, 0] * run / 40 + 0.5
    return np.where(np.isnan(M[:, 0]), np.nan, out)


def _beta(r, g):
    """Least-squares slope of each row of r on the same row of g, over the columns both have."""
    ok = ~np.isnan(r) & ~np.isnan(g)
    n = ok.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        rm = np.where(ok, r, 0).sum(axis=1) / n
        gm = np.where(ok, g, 0).sum(axis=1) / n
        dr = np.where(ok, r - rm[:, None], 0)
        dg = np.where(ok, g - gm[:, None], 0)
        vg = (dg * dg).sum(axis=1)
        b = (dr * dg).sum(axis=1) / vg
    return np.where((n >= 3) & (vg > 0), b, np.nan)


# ---------------------------------------------------------------- same-TS helpers

def _key_sums(M, key, n_key):
    """Per key and column: count of readings and their sum."""
    ok = ~np.isnan(M)
    Z = np.where(ok, M, 0.0)
    cnt = np.column_stack([np.bincount(key, weights=ok[:, j], minlength=n_key) for j in range(M.shape[1])])
    tot = np.column_stack([np.bincount(key, weights=Z[:, j], minlength=n_key) for j in range(M.shape[1])])
    return cnt, tot


def _key_mean(M, key, n_key):
    cnt, tot = _key_sums(M, key, n_key)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, tot / cnt, np.nan)


def _key_sd(M, key, n_key):
    """Per key and column: sample sd (ddof 1) of the rows' readings, two-pass."""
    cnt, tot = _key_sums(M, key, n_key)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = tot / cnt
        D = np.where(np.isnan(M), 0.0, M - mean[key])
        ss = np.column_stack([np.bincount(key, weights=D[:, j] ** 2, minlength=n_key) for j in range(M.shape[1])])
        sd = np.sqrt(ss / (cnt - 1))
    return np.where(cnt >= 2, sd, np.nan)


def _pct_within(values, key):
    """Mid-rank percentile of each value among the values with the same key (NaN stays NaN)."""
    s = pd.Series(values)
    g = s.groupby(key)
    return ((g.rank(method="average") - 0.5) / g.transform("count")).to_numpy()


# ---------------------------------------------------------------- the features

def compute(X):
    """All features for the rows of X (any dates: dev or test). X needs TS, GROUP, RET_1..20,
    SIGNED_VOLUME_1..20 and MEDIAN_DAILY_TURNOVER. Returns (F, catalog): F has one column per
    feature variant and lookback, in X's row order; catalog describes each column."""
    Rm = X[RET].to_numpy(dtype=float)
    Sm = X[SVOL].to_numpy(dtype=float)
    ts = pd.factorize(X["TS"])[0]
    grp = X["GROUP"].to_numpy()
    cell, cell_keys = pd.factorize(ts.astype(np.int64) * 8 + grp)
    n_ts, n_cell = ts.max() + 1, len(cell_keys)
    cell_ts = (np.asarray(cell_keys) // 8).astype(np.int64)

    G = _key_mean(Rm, cell, n_cell)                    # group daily mean, days 1..20 (cells x 20)
    Gd = _key_sd(Rm, cell, n_cell)                     # group dispersion, days 1..20
    Mk = _key_mean(Rm, ts, n_ts)                       # market daily mean, days 1..20
    cnt_c, tot_c = _key_sums(Rm, cell, n_cell)
    cnt_t, tot_t = _key_sums(Rm, ts, n_ts)
    with np.errstate(invalid="ignore", divide="ignore"):
        oc = cnt_t[cell_ts] - cnt_c
        O = np.where(oc > 0, (tot_t[cell_ts] - tot_c) / oc, np.nan)   # other groups' daily mean
    GS = _key_mean(Sm, cell, n_cell)                   # group mean signed volume, days 1..20

    kmean = {k: _mean_sd(Rm[:, :k])[0] for k in KS}    # each row's k-day mean
    F, cat = {}, []

    def add(name, values, feature, variant="", k=None, level="row", role="vote"):
        F[name] = np.asarray(values, dtype=float)
        cat.append({"name": name, "feature": feature, "variant": variant, "family": name.split("_k")[0],
                    "k": k, "level": level, "role": role})

    # The group's day
    add("f01", _bell_today(G)[cell], 1, level="cell")
    for k in KS:
        g2 = _key_mean(kmean[k][:, None], cell, n_cell)[:, 0]
        _, sd, n = _mean_sd(G[:, :k])
        with np.errstate(invalid="ignore"):
            add(f"f02_k{k}", ndtr(g2 / sd * np.sqrt(n))[cell], 2, k=k, level="cell")
    add("f03a", _key_mean(np.where(np.isnan(Rm[:, :1]), np.nan, Rm[:, :1] > 0), cell, n_cell)[cell, 0],
        3, "a", level="cell")
    for k in KS:
        up = np.where(np.isnan(kmean[k]), np.nan, kmean[k] > 0)[:, None]
        add(f"f03b_k{k}", _key_mean(up, cell, n_cell)[cell, 0], 3, "b", k=k, level="cell")
    for k in KS_PRESET:
        add(f"f04pct_k{k}", _window_pct(G[:, :k])[cell], 4, "pct", k=k, level="cell")
        add(f"f04z_k{k}", _bell_z(G[:, :k])[cell], 4, "z", k=k, level="cell")
        add(f"f04mm_k{k}", _minmax_pos(G[:, :k])[cell], 4, "mm", k=k, level="cell")
    add("f05", _window_pct(Gd)[cell], 5, level="cell", role="cond")
    for k in KS_VOL:
        add(f"f06_k{k}", _vol_ratio(G, k)[cell], 6, k=k, level="cell", role="cond")
    add("f07", _bell_today(O)[cell], 7, level="cell")
    for k in KS_MARKET:
        if k == 1:
            v = _bell_today(Mk)
        else:
            m8 = _key_mean(kmean[k][:, None], ts, n_ts)[:, 0]
            _, sd, n = _mean_sd(Mk[:, :k])
            with np.errstate(invalid="ignore"):
                v = ndtr(m8 / sd * np.sqrt(n))
        add(f"f08_k{k}", v[ts], 8, k=k, level="ts")

    # The allocation's own run
    for k in KS:
        add(f"f09_k{k}", _pct_within(kmean[k], ts), 9, k=k)
        add(f"f10_k{k}", _bell_tstat(Rm[:, :k]), 10, k=k)
        add(f"f11_k{k}", _up_share(Rm[:, :k]), 11, k=k)
    add("f12", _streak(Rm), 12)
    for k in KS_PRESET:
        add(f"f13pct_k{k}", _window_pct(Rm[:, :k]), 13, "pct", k=k)
        add(f"f13z_k{k}", _bell_z(Rm[:, :k]), 13, "z", k=k)
        add(f"f13mm_k{k}", _minmax_pos(Rm[:, :k]), 13, "mm", k=k)
    for k in KS_VOL:
        add(f"f14_k{k}", _vol_ratio(Rm, k), 14, k=k, role="cond")

    # Against its group
    add("f15", _pct_within(Rm[:, 0], cell), 15)
    for k in KS:
        add(f"f16_k{k}", _pct_within(kmean[k], cell), 16, k=k)
    add("f17", _pct_within(_beta(Rm, G[cell]), cell), 17, role="cond")

    # Signed volume
    for k in KS:
        add(f"f18_k{k}", _bell_z(Sm[:, 1:min(k + 1, 20)]), 18, k=k)
    add("f19", _bell_z(GS[:, 1:])[cell], 19, level="cell")

    # What kind of allocation
    with np.errstate(invalid="ignore", divide="ignore"):
        logt = np.log(X["MEDIAN_DAILY_TURNOVER"].to_numpy(dtype=float))
    add("f20", _pct_within(np.where(np.isfinite(logt), logt, np.nan), cell), 20, role="cond")

    catalog = pd.DataFrame(cat)
    catalog["k"] = catalog["k"].astype("Int64")
    return pd.DataFrame(F, index=X.index), catalog


def voting(catalog):
    """Names of the voting features (conditioners never vote alone)."""
    return catalog.loc[catalog["role"] == "vote", "name"].tolist()


# ---------------------------------------------------------------- features 23-37 (added 9 and 10 Dec)

def _sign_match_share(M, k):
    """Each row's share of day pairs among its first k columns (newest first) whose signs match. Pairs
    with a zero or missing day are skipped."""
    a, b = M[:, :k - 1], M[:, 1:k]
    ok = ~np.isnan(a) & ~np.isnan(b) & (a != 0) & (b != 0)
    n = ok.sum(axis=1)
    hit = (ok & (np.sign(a) == np.sign(b))).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, hit / n, np.nan)


def _cell_rank_corr(M, cell, n_cell, k):
    """Per cell: the mean, over the day pairs among the first k columns, of the rank correlation across the
    cell's rows between one day's returns and the day before's, as (x + 1) / 2. A pair counts in a cell
    with at least 3 rows holding both days and some spread in both."""
    total, count = np.zeros(n_cell), np.zeros(n_cell)
    for j in range(k - 1):
        both = ~np.isnan(M[:, j]) & ~np.isnan(M[:, j + 1])
        c = cell[both]
        ra = pd.Series(M[both, j]).groupby(c).rank().to_numpy()
        rb = pd.Series(M[both, j + 1]).groupby(c).rank().to_numpy()
        n = np.bincount(c, minlength=n_cell)
        sa, sb = np.bincount(c, ra, n_cell), np.bincount(c, rb, n_cell)
        with np.errstate(invalid="ignore", divide="ignore"):
            va = np.bincount(c, ra * ra, n_cell) - sa * sa / n
            vb = np.bincount(c, rb * rb, n_cell) - sb * sb / n
            r = (np.bincount(c, ra * rb, n_cell) - sa * sb / n) / np.sqrt(va * vb)
        good = (n >= 3) & (va > 1e-9) & (vb > 1e-9)
        total[good] += r[good]
        count[good] += 1
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(count > 0, (total / count + 1) / 2, np.nan)


def _moments(M):
    """Per row: days present n, and the central moments m2, m3, m4 (divided by n), skipping NaN."""
    mean, _, n = _mean_sd(M)
    D = np.where(np.isnan(M), 0.0, M - mean[:, None])
    with np.errstate(invalid="ignore", divide="ignore"):
        return n, (D ** 2).sum(axis=1) / n, (D ** 3).sum(axis=1) / n, (D ** 4).sum(axis=1) / n


def compute_new(X):
    """Features 23-37 of CLAUDE.md (added 9 and 10 Dec), each a number from 0 to 1, under the same rule 1
    and conventions as compute(). X as for compute(). Returns (F, catalog) like compute().

    Choices CLAUDE.md leaves open (DEFAULT):
    - 25 skips day pairs with a zero or missing day. 26 needs 3 rows with both days in the cell.
    - 27 has one column per source group h (1-4, variant "h1".."h4"); a row of group h gets no reading.
    - 28's fast half: turnover strictly above the group's median that day.
    - 30 and 31 use SIGNED_VOLUME_1..k (today included), demeaned like 18.
    - 32: a day with a missing signed volume weighs 1; a row whose 20 days have no signed volume
      weighs every day 1.
    - 33 counts a sum of exactly 0 as not above 0.
    - 36: the skewness m3 / m2^1.5 over its standard error for normal days, sqrt(6(n - 2) / ((n + 1)(n + 3))).
      This gives the same number as the adjusted skewness over the standard error quoted in CLAUDE.md.
      36 and 37 need 10 days and some spread."""
    Rm = X[RET].to_numpy(dtype=float)
    Sm = X[SVOL].to_numpy(dtype=float)
    n_rows = len(Rm)
    rows = np.arange(n_rows)
    ts = pd.factorize(X["TS"])[0]
    grp = X["GROUP"].to_numpy()
    cell, cell_keys = pd.factorize(ts.astype(np.int64) * 8 + grp)
    n_ts, n_cell = ts.max() + 1, len(cell_keys)
    cell_ts = (np.asarray(cell_keys) // 8).astype(np.int64)
    cell_grp = (np.asarray(cell_keys) % 8).astype(np.int64)
    G = _key_mean(Rm, cell, n_cell)
    _, sd20, _ = _mean_sd(Rm)
    F, cat = {}, []

    def add(name, values, feature, variant="", k=None, level="row", role="vote"):
        F[name] = np.asarray(values, dtype=float)
        cat.append({"name": name, "feature": feature, "variant": variant, "family": name.split("_k")[0],
                    "k": k, "level": level, "role": role})

    # Today's move, sized
    add("f23", _bell_today(Rm), 23)
    add("f24", _bell_today(Rm - G[cell]), 24)

    # Is momentum working now?
    for k in KS:
        add(f"f25_k{k}", _key_mean(_sign_match_share(Rm, k)[:, None], cell, n_cell)[cell, 0], 25, k=k,
            level="cell", role="cond")
    for k in KS:
        add(f"f26_k{k}", _cell_rank_corr(Rm, cell, n_cell, k)[cell], 26, k=k, level="cell", role="cond")

    # Other groups and the fast half
    v01 = _bell_today(G)
    for h in (1, 2, 3, 4):
        by_ts = np.full(n_ts, np.nan)
        hc = np.flatnonzero(cell_grp == h)
        by_ts[cell_ts[hc]] = v01[hc]
        add(f"f27_h{h}", np.where(grp != h, by_ts[ts], np.nan), 27, f"h{h}", level="cell")
    tov = X["MEDIAN_DAILY_TURNOVER"].to_numpy(dtype=float)
    fast = tov > pd.Series(tov).groupby(cell).transform("median").to_numpy()      # NaN is never fast
    add("f28", _bell_today(_key_mean(np.where(fast[:, None], Rm, np.nan), cell, n_cell))[cell], 28, level="cell")

    # The own move, other ways
    beta = _beta(Rm, G[cell])
    add("f29", _bell_today(Rm - beta[:, None] * G[cell]), 29)
    r1 = Rm[:, 0]
    for k in KS:
        f30 = _bell_z(Sm[:, :k])
        add(f"f30_k{k}", f30, 30, k=k)
        add(f"f31_k{k}", np.where(r1 > 0, f30, np.where(r1 < 0, 1 - f30, np.nan)), 31, k=k, role="cond")
    A = np.abs(Sm)
    a_n = (~np.isnan(A)).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        W = A / (np.nansum(A, axis=1) / a_n)[:, None]
    W = np.where(np.isfinite(W), W, 1.0)
    for k in KS:
        ok = ~np.isnan(Rm[:, :k])
        num = np.where(ok, W[:, :k] * Rm[:, :k], 0.0).sum(axis=1)
        den = sd20 * np.sqrt(np.where(ok, W[:, :k] ** 2, 0.0).sum(axis=1))
        with np.errstate(invalid="ignore", divide="ignore"):
            add(f"f32_k{k}", np.where(ok.any(axis=1) & (den > 0), ndtr(num / den), np.nan), 32, k=k)
    sums = np.column_stack([np.where(np.isnan(Rm[:, :k]).all(axis=1), np.nan, np.nansum(Rm[:, :k], axis=1))
                            for k in (1, 3, 5, 10, 20)])
    add("f33", _up_share(sums), 33)
    absR = np.abs(Rm)
    for k in KS:
        Ak = np.where(np.isnan(absR[:, :k]), -1.0, absR[:, :k])
        big = Rm[rows, np.argmax(Ak, axis=1)]
        with np.errstate(invalid="ignore"):
            add(f"f34_k{k}", np.where(Ak.max(axis=1) >= 0, ndtr(big / sd20), np.nan), 34, k=k)
    present = ~np.isnan(absR)
    med = np.full(n_rows, np.nan)
    has = present.any(axis=1)
    med[has] = np.nanmedian(absR[has], axis=1)
    real = absR >= med[:, None]                                                # NaN compares False
    with np.errstate(invalid="ignore"):
        add("f35", np.where(real.any(axis=1), ndtr(Rm[rows, np.argmax(real, axis=1)] / sd20), np.nan), 35)

    # Shape of the 20 days
    n, m2, m3, m4 = _moments(Rm)
    ok = (n >= SHAPE_MIN_DAYS) & (m2 > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        skew_z = (m3 / m2 ** 1.5) / np.sqrt(6 * (n - 2) / ((n + 1) * (n + 3)))
        kurt = m4 / m2 ** 2 - 3
    add("f36", np.where(ok, ndtr(skew_z), np.nan), 36)
    add("f37", _pct_within(np.where(ok, kurt, np.nan), cell), 37, role="cond")

    catalog = pd.DataFrame(cat)
    catalog["k"] = catalog["k"].astype("Int64")
    return pd.DataFrame(F, index=X.index), catalog


def compute_report(X):
    """Features 38 and 39 of CLAUDE.md (added 10 Dec, after the pairs screen; found on dev): report days. Both are
    conditioners. X as for compute(). Returns (F, catalog) like compute().
    - 38, report day (c): the share of the rows on the same TS that have SIGNED_VOLUME_1. On about one date a
      week every row has it (the top half); on the other dates about 9% of rows do.
    - 39, reports daily (c): on a date that is not a report day (38 at or below 0.5), 1 where the row has
      SIGNED_VOLUME_1 and 0 where it does not. No reading on a report day, where every row has it.
    Rule 1: 38 uses only the rows on the row's own TS; 39 uses the row itself and 38."""
    ts = pd.factorize(X["TS"])[0]
    has = X["SIGNED_VOLUME_1"].notna().to_numpy()
    f38 = (np.bincount(ts, weights=has) / np.bincount(ts))[ts]
    f39 = np.where(f38 > REPORT_DAY_SHARE, np.nan, has.astype(float))
    catalog = pd.DataFrame([
        {"name": "f38", "feature": 38, "variant": "", "family": "f38", "k": None, "level": "ts", "role": "cond"},
        {"name": "f39", "feature": 39, "variant": "", "family": "f39", "k": None, "level": "row", "role": "cond"}])
    catalog["k"] = catalog["k"].astype("Int64")
    return pd.DataFrame({"f38": f38, "f39": f39}, index=X.index), catalog


def compute_all(X):
    """Features 1-21, 23-37, 38 and 39 together (22 still comes from follow_through)."""
    parts = [compute(X), compute_new(X), compute_report(X)]
    return pd.concat([f for f, _ in parts], axis=1), pd.concat([c for _, c in parts], ignore_index=True)


def _corr_by(key, a, b):
    """Pearson correlation of a and b within each key, two-pass. Returns (corr, n) per key value."""
    df = pd.DataFrame({"k": key, "a": a, "b": b})
    g = df.groupby("k")
    da = df["a"] - g["a"].transform("mean")
    db = df["b"] - g["b"].transform("mean")
    sums = pd.DataFrame({"k": key, "ab": da * db, "aa": da * da, "bb": db * db}).groupby("k").sum()
    n = g.size()
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = sums["ab"] / np.sqrt(sums["aa"] * sums["bb"])
    ok = (n >= FT_MIN_ROWS) & (sums["aa"] > 0) & (sums["bb"] > 0)
    return corr.where(ok), n


def follow_through(X, target, rows):
    """Feature 22, follow-through (c), measured on a picking window only (rule 1's one exception).

    rows: boolean mask over X's rows, the window. Only target[rows] is read, so the fold's targets
    (and the sealed block's, until it is opened) never enter.
    Per allocation: own = the Pearson correlation of RET_1 and target over its window rows (DEFAULT:
    Pearson on the raw values), n = those rows; group = the same correlation over all its group's
    window rows; value = (n x own + 600 x group) / (n + 600). An allocation with fewer than 3 window
    rows or no spread takes its group's value; a group with no window rows gives no reading (NaN).
    The row value ranks the allocation's value within its group on the same TS (mid-ranks, as 20),
    so the top half (above 0.5) is trend-like and the bottom half reverting.
    Returns (x for every row of X, one line per allocation: GROUP, n, own, group, value)."""
    rows = np.asarray(rows, dtype=bool)
    alloc = X["ALLOCATION"].to_numpy()
    grp = X["GROUP"].to_numpy()
    r1 = X["RET_1"].to_numpy(dtype=float)[rows]
    tg = np.asarray(target, dtype=float)[rows]
    ok = np.isfinite(r1) & np.isfinite(tg)
    a_w, g_w, r1, tg = alloc[rows][ok], grp[rows][ok], r1[ok], tg[ok]
    own, n = _corr_by(a_w, r1, tg)
    gcorr, _ = _corr_by(g_w, r1, tg)
    table = pd.DataFrame({"ALLOCATION": pd.unique(alloc)})
    table["GROUP"] = table["ALLOCATION"].map(pd.Series(grp, index=alloc).groupby(level=0).first())
    table["n"] = table["ALLOCATION"].map(n).fillna(0).astype(int)
    table["own"] = table["ALLOCATION"].map(own)
    table["group"] = table["GROUP"].map(gcorr)
    pulled = (table["n"] * table["own"] + FT_PRIOR_ROWS * table["group"]) / (table["n"] + FT_PRIOR_ROWS)
    table["value"] = np.where(table["own"].notna(), pulled, table["group"])
    value = pd.Series(table["value"].to_numpy(), index=table["ALLOCATION"]).reindex(alloc).to_numpy()
    cell = pd.factorize(pd.factorize(X["TS"])[0].astype(np.int64) * 8 + grp)[0]
    x = _pct_within(value, cell)
    return x, table.sort_values(["GROUP", "ALLOCATION"]).reset_index(drop=True)


def follow_through_blocks(X, target, block):
    """Feature 22 for a picking window cut into blocks (fix 1, 8 Dec).

    block: per row of X, its window block (0, 1, 2) or -1 outside the window (the fold).
    A row in block b gets 22 measured on the window's other blocks, so a pair using 22 is never
    judged on the targets that measured it. A row outside the window gets 22 measured on the whole
    window. Only window rows' targets are read. Returns (x for every row of X, the tables:
    "window" for the whole window, and b for the one measured without block b)."""
    block = np.asarray(block)
    inside = block >= 0
    x, table = follow_through(X, target, inside)
    tables = {"window": table}
    for b in np.unique(block[inside]):
        xb, tables[int(b)] = follow_through(X, target, inside & (block != b))
        x = np.where(block == b, xb, x)
    return x, tables
