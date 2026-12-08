"""Checks for features.py on made-up data with known answers. Run: python test_features.py"""
import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata

import features as ft

RET, SVOL = ft.RET, ft.SVOL


def frame(rets, groups, ts="D0", svols=None, turnover=None):
    """Rows on one TS from lists of 20 returns (RET_1 first)."""
    rets = np.asarray(rets, dtype=float)
    X = pd.DataFrame(rets, columns=RET)
    sv = np.zeros_like(rets) if svols is None else np.asarray(svols, dtype=float)
    X[SVOL] = sv
    X["MEDIAN_DAILY_TURNOVER"] = 1.0 if turnover is None else turnover
    X["GROUP"] = groups
    X["TS"] = ts
    X["ALLOCATION"] = [f"A{i}" for i in range(len(X))]
    return X


def synth(n_dates=30, groups=(1, 2, 3, 4), per_group=6, seed=0):
    """Made-up rows: independent random windows, several TS, four groups."""
    rng = np.random.default_rng(seed)
    parts = []
    for d in range(n_dates):
        g = np.repeat(groups, per_group)
        X = frame(rng.normal(0, 0.01, (len(g), 20)), g, ts=f"D{d:04d}",
                  svols=rng.normal(0, 1, (len(g), 20)), turnover=rng.lognormal(0, 1, len(g)))
        X.loc[rng.uniform(size=len(X)) < 0.3, "SIGNED_VOLUME_1"] = np.nan
        parts.append(X)
    return pd.concat(parts, ignore_index=True)


def tail(n, seed):
    return list(np.random.default_rng(seed).normal(0, 1, n))


def test_own_run_known_answers():
    rows = [[5, 1, 2, 3, 4] + tail(15, 1),           # today highest of 5; path ends at its top
            [-3, 1, 1, 1, 1] + tail(15, 2),          # today lowest; path ends a quarter up its range
            [1, 2, 3, -1] + tail(16, 3)]             # a 3-day up streak
    F, _ = ft.compute(frame(rows, [1, 1, 1]))
    assert np.isclose(F.loc[0, "f13pct_k5"], 0.9) and np.isclose(F.loc[1, "f13pct_k5"], 0.1)
    assert np.isclose(F.loc[0, "f13z_k5"], norm.cdf(2 / np.std([5, 1, 2, 3, 4], ddof=1)))
    assert np.isclose(F.loc[0, "f13mm_k5"], 1.0) and np.isclose(F.loc[1, "f13mm_k5"], 0.25)
    assert np.isclose(F.loc[1, "f11_k5"], 0.8) and np.isclose(F.loc[1, "f11_k3"], 2 / 3)
    assert np.isclose(F.loc[1, "f12"], 0.5 - 1 / 40) and np.isclose(F.loc[2, "f12"], 0.5 + 3 / 40)
    assert np.isclose(F.loc[2, "f10_k3"], norm.cdf(2 / 1 * np.sqrt(3)))
    for k in (3, 5, 10):
        r = np.std(rows[2][:k], ddof=1) / np.std(rows[2], ddof=1)
        assert np.isclose(F.loc[2, f"f14_k{k}"], r / (1 + r))


def test_streak_edges():
    rows = [[0.0] + tail(19, 4),                                   # a flat day has no streak
            [1, 1, np.nan, 1] + tail(16, 5),                       # a missing day ends the streak
            [-1] * 20]                                             # the longest down streak
    F, _ = ft.compute(frame(rows, [1, 1, 1]))
    assert np.allclose(F["f12"], [0.5, 0.5 + 2 / 40, 0.0])


def test_group_and_market_values():
    rng = np.random.default_rng(6)
    rows = rng.normal(0, 1, (5, 20))
    X = frame(rows, [1, 1, 1, 2, 2])
    F, _ = ft.compute(X)
    G1, G2, M = rows[:3].mean(0), rows[3:].mean(0), rows.mean(0)
    phi = lambda s: norm.cdf(s[0] / np.std(s, ddof=1))
    assert np.allclose(F.loc[:2, "f01"], phi(G1)) and np.allclose(F.loc[3:, "f01"], phi(G2))
    assert np.allclose(F.loc[:2, "f07"], phi(G2)) and np.allclose(F.loc[3:, "f07"], phi(G1))
    assert np.allclose(F["f08_k1"], phi(M))
    for k in (3, 5, 10, 20):
        t = rows[:3, :k].mean(1).mean() / np.std(G1[:k], ddof=1) * np.sqrt(k)
        assert np.allclose(F.loc[:2, f"f02_k{k}"], norm.cdf(t))
        t8 = rows[:, :k].mean(1).mean() / np.std(M[:k], ddof=1) * np.sqrt(k)
        assert np.allclose(F[f"f08_k{k}"], norm.cdf(t8))
        assert np.allclose(F.loc[:2, f"f03b_k{k}"], (rows[:3, :k].mean(1) > 0).mean())
    assert np.allclose(F.loc[:2, "f03a"], (rows[:3, 0] > 0).mean())
    disp = rows[:3].std(0, ddof=1)
    assert np.allclose(F.loc[:2, "f05"], (rankdata(disp)[0] - 0.5) / 20)
    for k in (3, 5, 10):
        r = np.std(G1[:k], ddof=1) / np.std(G1, ddof=1)
        assert np.allclose(F.loc[:2, f"f06_k{k}"], r / (1 + r))
    for k in (5, 10, 20):
        assert np.allclose(F.loc[:2, f"f04pct_k{k}"], (rankdata(G1[:k])[0] - 0.5) / k)
        assert np.allclose(F.loc[:2, f"f04z_k{k}"], norm.cdf((G1[0] - G1[:k].mean()) / np.std(G1[:k], ddof=1)))


def test_ranks():
    rng = np.random.default_rng(7)
    rows = rng.normal(0, 1, (6, 20))
    F, _ = ft.compute(frame(rows, [1, 1, 1, 2, 2, 2]))
    for k in (3, 20):
        m = rows[:, :k].mean(1)
        assert np.allclose(F[f"f09_k{k}"], (rankdata(m) - 0.5) / 6)                    # whole TS
        assert np.allclose(F.loc[:2, f"f16_k{k}"], (rankdata(m[:3]) - 0.5) / 3)        # within group
    assert np.allclose(F.loc[3:, "f15"], (rankdata(rows[3:, 0]) - 0.5) / 3)


def test_beta():
    u = np.random.default_rng(8).normal(0, 1, 20)
    F, _ = ft.compute(frame([u, 3 * u], [1, 1]))                   # group mean 2u: betas 0.5 and 1.5
    assert np.allclose(F["f17"], [0.25, 0.75])


def test_signed_volume():
    rng = np.random.default_rng(9)
    sv = rng.normal(0, 1, (3, 20))
    F, _ = ft.compute(frame(rng.normal(0, 1, (3, 20)), [1, 1, 1], svols=sv))
    for k in (3, 5, 10, 20):
        w = sv[:, 1:min(k + 1, 20)]
        assert np.allclose(F[f"f18_k{k}"], norm.cdf((w[:, 0] - w.mean(1)) / w.std(1, ddof=1)))
    g = sv.mean(0)[1:]
    assert np.allclose(F["f19"], norm.cdf((g[0] - g.mean()) / np.std(g, ddof=1)))


def test_turnover_rank():
    F, _ = ft.compute(frame(np.ones((3, 20)), [1, 1, 1], turnover=[5.0, 1.0, np.nan]))
    assert np.isclose(F.loc[0, "f20"], 0.75) and np.isclose(F.loc[1, "f20"], 0.25) and np.isnan(F.loc[2, "f20"])


def test_nothing_from_other_dates():
    """Rule 1: a date's values do not change when every other date is removed."""
    X = synth(seed=10)
    full, _ = ft.compute(X)
    keep = X["TS"].isin(["D0003", "D0017", "D0029"])
    part, _ = ft.compute(X[keep])
    assert np.allclose(full[keep].to_numpy(), part.to_numpy(), rtol=0, atol=1e-12, equal_nan=True)


def test_row_order_does_not_matter():
    X = synth(seed=11)
    full, _ = ft.compute(X)
    perm = np.random.default_rng(11).permutation(len(X))
    shuffled, _ = ft.compute(X.iloc[perm])
    assert np.allclose(full.loc[shuffled.index].to_numpy(), shuffled.to_numpy(), rtol=0, atol=1e-12,
                       equal_nan=True)


def test_ranges_levels_and_catalog():
    X = synth(seed=12)
    F, cat = ft.compute(X)
    v = F.to_numpy()
    assert np.all((v[~np.isnan(v)] >= 0) & (v[~np.isnan(v)] <= 1))
    assert len(ft.voting(cat)) == 57 and (cat["role"] == "cond").sum() == 9
    assert set(cat.loc[cat["role"] == "cond", "feature"]) == set(ft.CONDITIONERS)
    cell = X["TS"] + "|" + X["GROUP"].astype(str)
    for _, c in cat.iterrows():
        if c["level"] == "row":
            continue
        key = cell if c["level"] == "cell" else X["TS"]
        assert F[c["name"]].groupby(key).nunique(dropna=False).max() == 1, c["name"]
    assert F.notna().mean().min() > 0.95


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items() if name.startswith("test_") and callable(fn)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"ok    {name}")
        except Exception as e:                                          # report every failure, then exit 1
            failed += 1
            print(f"FAIL  {name}: {type(e).__name__}: {e}")
    print(f"{len(tests) - failed}/{len(tests)} passed")
    raise SystemExit(1 if failed else 0)
