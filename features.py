"""Features 1-21 of CLAUDE.md ("Features (final, confirmed by Kiran 7 Dec)"), each a number from 0 to 1.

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
CONDITIONERS = (5, 6, 14, 17, 20)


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
