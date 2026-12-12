"""Checks for grid.py on made-up data with known answers. Run: python test_grid.py"""
import numpy as np
import pandas as pd

import features as ft
import grid


def frame(date, group, y, n_dates=None, decisions=(10,), window=10):
    n_dates = n_dates or int(np.max(date)) + 1
    return grid.Frame(date, group, y, np.arange(n_dates), decisions=np.array(decisions), window=window)


# ---------------------------------------------------------------- thresholds and the own P&L

def test_thresholds_are_strict():
    x = np.array([0.5, 0.55, 0.550000000001, 0.95, 0.96, 0.45, np.nan, 0.05, 0.04])
    n = len(x)
    fr = frame(np.zeros(n, int), np.ones(n, int), np.ones(n, int), n_dates=1)
    S, C = grid.threshold_sums(fr, x)
    votes = C[0, 0]                                       # date 0, group 1, per threshold
    assert votes[0] == 7, votes                           # every finite value but 0.5
    assert votes[1] == 5, votes                           # |d| = 0.05 exactly is silent at t = 0.05
    assert votes[9] == 2, votes                           # t = 0.45: only 0.96 and 0.04 (|d| = 0.46)
    t0 = np.array([0, 1, 1, 1, 1, -1, 0, -1, -1])         # signs at t = 0; every row went up (bet +1)
    assert S[0, 0, 0] == t0.sum()


def test_own_pnl_for_A_and_B():
    # date 0: group 1 x = 0.8, 0.3, 0.5 (y 1, 1, 0); group 2 x = 0.9, NaN (y 0, 1). date 1: group 1 x = 0.6 (y 0)
    date = np.array([0, 0, 0, 0, 0, 1])
    group = np.array([1, 1, 1, 2, 2, 1])
    y = np.array([1, 1, 0, 0, 1, 0])
    x = np.array([0.8, 0.3, 0.5, 0.9, np.nan, 0.6])
    fr = frame(date, group, y, n_dates=2)
    S, C = grid.threshold_sums(fr, x)
    pA, vA = grid.unit_pnl(fr, S, C, "all")
    p1, _ = grid.unit_pnl(fr, S, C, "1")
    p2, v2 = grid.unit_pnl(fr, S, C, "2")
    j25 = int(np.flatnonzero(np.isclose(grid.T, 0.25))[0])
    assert np.allclose(pA[0], [-1 / 5, -1.0])              # t = 0: (0 - 1) / 5 rows; then -1 / 1 row
    assert np.allclose(p1[0], [0.0, -1.0]) and np.allclose(p2[0], [-0.5, 0.0])
    assert np.allclose(pA[j25], [0.0, 0.0]) and np.allclose(p1[j25, 0], 1 / 3) and np.allclose(p2[j25, 0], -0.5)
    assert vA[0].tolist() == [True, True] and v2[0].tolist() == [True, False]
    assert fr.has["2"].tolist() == [True, False]          # date 1 is not one of group 2's dates
    assert np.allclose(fr.always1["all"], [(2 * 3 - 5) / 5, -1.0])


def test_combine_forms():
    x = np.array([0.9, 0.9, 0.9, 0.2, np.nan])
    p = np.array([0.7, 0.3, 0.5, 0.3, 0.7])
    assert np.allclose(grid.combine(x, p, "top"), [0.9, np.nan, np.nan, np.nan, np.nan], equal_nan=True)
    assert np.allclose(grid.combine(x, p, "bottom"), [np.nan, 0.9, np.nan, 0.2, np.nan], equal_nan=True)
    assert np.allclose(grid.combine(x, p, "flip"), [0.9, 0.1, 0.5, 0.8, np.nan], equal_nan=True)


# ---------------------------------------------------------------- window statistics, floor, drawdown

def random_frame(seed=1, n_dates=120, rows_per_date=30, decisions=(60, 90, 120), window=60):
    rng = np.random.default_rng(seed)
    date = np.repeat(np.arange(n_dates), rows_per_date)
    group = np.tile(np.arange(rows_per_date) % 4 + 1, n_dates)
    y = (rng.uniform(size=len(date)) < 0.52).astype(int)
    fr = frame(date, group, y, n_dates=n_dates, decisions=decisions, window=window)
    return rng, fr, date, group, y


def test_window_stats_match_a_direct_computation():
    rng, fr, date, group, y = random_frame()
    xs = [rng.uniform(size=len(date)) for _ in range(2)]
    for unit in ("all", "3"):
        pv = [grid.unit_pnl(fr, *grid.threshold_sums(fr, x), unit) for x in xs]
        P, V = np.stack([p for p, _ in pv]), np.stack([v for _, v in pv])
        st = grid.window_stats(fr, unit, P, V, np.arange(3))
        for w in range(3):
            lo, hi = fr.lo[w], fr.hi[w]
            keep = fr.has[unit][lo:hi]
            for i, j in ((0, 0), (1, 4), (1, 9)):
                p = P[i, j, lo:hi][keep]
                a = fr.always1[unit][lo:hi][keep]
                sh = p.mean() / p.std(ddof=1) * np.sqrt(252)
                assert np.isclose(st["sharpe"][i, j, w], sh), (unit, w, i, j)
                assert np.isclose(st["corr"][i, j, w], np.corrcoef(p, a)[0, 1])
                assert st["votes"][i, j, w] == V[i, j, lo:hi][keep].sum()
                assert st["dates"][w] == keep.sum() == 60


def test_floor3_with_missing_scores():
    s = np.array([[1.0, 2.0, 3.0, 4.0], [5.0, -np.inf, 6.0, 7.0], [8.0, 9.0, 10.0, 11.0]])
    f = grid.floor3(s)
    for i in range(3):
        for j in range(4):
            nb = s[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2]
            assert f[i, j] == nb.min()
    assert f[0, 3] == 3.0 and f[2, 3] == 6.0 and np.isneginf(f[1, 0])
    one = grid.floor3(np.array([[3.0, 1.0, 2.0, 5.0]]))                 # no lookbacks: 1 x 3
    assert one.tolist() == [[1.0, 1.0, 1.0, 2.0]]


def test_drawdown_counts_the_start_as_a_high():
    assert grid.max_drawdown(np.array([-1.0, 2.0, -3.0, 1.0])) == 3.0      # 1 down to -2
    assert grid.max_drawdown(np.array([-1.0, -1.0])) == 2.0                # starts below 0
    assert grid.max_drawdown(np.array([1.0, 1.0])) == 0.0
    assert np.allclose(grid.max_drawdown(np.array([[1.0, -2.0], [-0.5, 0.2]])), [2.0, 0.5])


# ---------------------------------------------------------------- the gates

def gates_frame(seed, n_dates=300, rows_per_date=40, up=0.5, window=300):
    rng = np.random.default_rng(seed)
    date = np.repeat(np.arange(n_dates), rows_per_date)
    group = np.tile(np.arange(rows_per_date) % 2 + 1, n_dates)
    y = (rng.uniform(size=len(date)) < up).astype(int)
    fr = frame(date, group, y, n_dates=n_dates, decisions=(n_dates,), window=window)
    return rng, fr, date, group, y


def grid_of(fr, xs, unit="all", windows=(0,)):
    pv = [grid.unit_pnl(fr, *grid.threshold_sums(fr, x), unit) for x in xs]
    return grid.grid_unit(fr, unit, np.stack([p for p, _ in pv]), np.stack([v for _, v in pv]), np.array(windows))


def test_correlation_gate_stops_a_cell_that_rides_the_drift():
    """Every row calls up and most rows go up: a high Sharpe and floor, but its P&L is always 1's."""
    rng, fr, date, group, y = gates_frame(3, up=0.6)
    g = grid_of(fr, [np.full(len(date), 0.9)])
    assert np.nanmax(g["floor"][+1]) > 3 and np.nanmax(g["corr"]) > 0.99
    assert not g["surv"][1.2][+1].any()


def test_ten_date_guard():
    n_dates = 60
    date = np.repeat(np.arange(n_dates), 4)
    group = np.ones(len(date), int)
    y = np.ones(len(date), int)
    for n_vote in (9, 10):
        x = np.full(len(date), 0.5)
        x[date < n_vote] = 0.99                         # right on n_vote dates, silent elsewhere
        fr = frame(date, group, y, n_dates=n_dates, decisions=(n_dates,), window=n_dates)
        g = grid_of(fr, [x])
        assert g["valid"][0, 0, 0] == (n_vote >= 10)
        assert g["votes"][0, 0, 0] == n_vote
        assert np.isfinite(g["floor"][+1][0, 0, 0]) == (n_vote >= 10)


def test_drawdown_gate_and_its_scale():
    """A cell that loses on a run of dates fails the 30% drawdown at 15% a year; the same P&L without the run passes."""
    rng, fr, date, group, y = gates_frame(4)
    x = np.where(y == 1, 0.9, 0.1)                       # right on every row ...
    flip = (np.arange(len(date)) % 40 < 25) & (rng.uniform(size=len(date)) < 0.2)
    x = np.where(flip, 1 - x, x)                         # ... except a random fifth of 25 rows a date
    g = grid_of(fr, [x])
    assert g["surv"][1.5][+1][0, 0, 0] and g["dd"][+1][0, 0, 0] < 0.30
    bad = x.copy()
    run = (date >= 100) & (date < 160)
    bad[run] = 1 - bad[run]                              # wrong on every row for 60 dates
    g2 = grid_of(fr, [bad])
    dd = g2["dd"][+1][0, 0, 0]
    p, _ = grid.unit_pnl(fr, *grid.threshold_sums(fr, bad), "all")
    direct = grid.max_drawdown(p[0]) * 0.15 / (p[0].std(ddof=1) * np.sqrt(252))
    assert np.isclose(dd, direct) and dd > 0.40 and not g2["surv"][1.2][+1][0, 0, 0]


# ---------------------------------------------------------------- share, setting, band

def fake_grid(n_k=2, w=1):
    shape = (n_k, grid.N_T, w)
    g = dict(sharpe=np.zeros(shape), votes=np.full(shape, 50), sd=np.ones(shape), corr=np.zeros(shape),
             valid=np.ones(shape, bool), floor={+1: np.zeros(shape), -1: np.zeros(shape)},
             dd={+1: np.zeros(shape), -1: np.zeros(shape)}, dates=np.full(w, 600))
    g["surv"] = {F: {+1: np.zeros(shape, bool), -1: np.zeros(shape, bool)} for F in grid.FLOORS}
    return g


def test_share_and_setting_ties():
    g = fake_grid()
    F = 1.5
    for i, j, fl, sh in ((0, 3, 2.0, 3.0), (1, 2, 2.0, 3.0), (1, 5, 2.0, 2.5), (0, 7, 1.8, 9.0)):
        g["surv"][F][+1][i, j, 0] = True
        g["floor"][+1][i, j, 0], g["sharpe"][i, j, 0] = fl, sh
    g["surv"][F][-1][0, 0, 0] = True
    n_mom, n_rev, d, share, cell = grid.pick_setting(g, F, 0)
    assert (n_mom, n_rev, d) == (4, 1, 1) and np.isclose(share, 3 / 20)
    assert cell == (1, 2)                                # floor tie, Sharpe tie: the lower t wins
    g["floor"][+1][0, 7, 0] = 2.1
    assert grid.pick_setting(g, F, 0)[4] == (0, 7)       # the highest floor first
    g["floor"][+1][0, 7, 0] = 1.8
    g["sharpe"][1, 5, 0] = 3.5
    assert grid.pick_setting(g, F, 0)[4] == (1, 5)       # then the higher Sharpe
    h = fake_grid()
    for i in (0, 1):
        h["surv"][F][+1][i, 4, 0] = True
        h["floor"][+1][i, 4, 0], h["sharpe"][i, 4, 0] = 2.0, 3.0
    assert grid.pick_setting(h, F, 0)[4] == (0, 4)       # then the shorter lookback
    h["surv"][F][-1][0, 0, 0] = h["surv"][F][-1][0, 1, 0] = True
    assert grid.pick_setting(h, F, 0)[2:] == (0, 0.0, None)   # as many each way: no direction, share 0
    g = fake_grid()
    g["surv"][F][-1][1, 1, 0] = True
    g["floor"][-1][1, 1, 0], g["sharpe"][1, 1, 0] = 1.6, -2.0
    n_mom, n_rev, d, share, cell = grid.pick_setting(g, F, 0)
    assert d == -1 and cell == (1, 1) and np.isclose(share, 1 / 20)


def test_band_needs_all_three_presets():
    z, pct, mm = fake_grid(), fake_grid(), fake_grid()
    for g in (z, pct, mm):
        g["surv"][1.5][+1][0, 0, 0] = True
    z["surv"][1.5][+1][1, 1, 0] = pct["surv"][1.5][+1][1, 1, 0] = True     # mm fails this cell
    z["surv"][1.5][-1][0, 2, 0] = pct["surv"][1.5][-1][0, 2, 0] = mm["surv"][1.5][+1][0, 2, 0] = True
    out = grid.apply_band(z, [pct, mm])
    assert out["surv"][1.5][+1][0, 0, 0] and not out["surv"][1.5][+1][1, 1, 0]
    assert not out["surv"][1.5][-1][0, 2, 0]             # mm survived the cell in the other direction only


# ---------------------------------------------------------------- the series from step 1's tables

def fake_catalog():
    rows = []
    for fam, ks, level in (("f09", ft.KS, "row"), ("f13z", ft.KS_PRESET, "row"), ("f13pct", ft.KS_PRESET, "row"),
                           ("f13mm", ft.KS_PRESET, "row"), ("f02", ft.KS, "cell"), ("f06", ft.KS_VOL, "cell"),
                           ("f14", ft.KS_VOL, "row"), ("f30", ft.KS, "row"), ("f31", ft.KS, "row")):
        rows += [dict(name=f"{fam}_k{k}", family=fam, k=k, level=level) for k in ks]
    rows += [dict(name=n, family=n, k=None, level=lv) for n, lv in (("f12", "row"), ("f20", "row"), ("f22", "row"))]
    cat = pd.DataFrame(rows)
    cat["k"] = cat["k"].astype("Int64")
    return cat


def test_series_from_step1_tables():
    cat = fake_catalog()
    singles = pd.DataFrame(dict(series=["f09_k3", "f09_k3", "f09_k10", "f13z_k10", "f12"],
                                group_set=["all", "2", "4", "all", "1"], goes_on=[True, True, False, True, False]))
    written = pd.DataFrame(dict(group_set=["all", "3", "3"], pair=["P4", "P4", "P3"], k=[20, 5, 10],
                                passes=[True, False, True]))
    sweep = pd.DataFrame(dict(group_set=["all", "all", "2", "all", "all"],
                              feature=["f12", "f12", "f30_k20", "f13z_k10", "f12"],
                              partner=["f14_k3", "f14_k10", "f31_k5", "f14_k5", "f22"],
                              half=["top", "top", "top", "top", "bottom"], passes=[True, True, True, True, False]))
    s = {x.sid: x for x in grid.step1_series(singles, written, sweep, cat)}
    assert set(s) == {"f09", "f13z", "P4", "P3", "f12|f14_top", "f30_k20|f31_top", "f13z_k10|f14_top"}
    assert s["f09"].units == ("all", "2") and s["f09"].ks == (3, 5, 10, 20)
    assert s["f09"].feature == ("f09_k3", "f09_k5", "f09_k10", "f09_k20") and not s["f09"].shadows
    assert [h.sid for h in s["f13z"].shadows] == ["f13pct", "f13mm"] and s["f13z"].shadows[1].ks == (5, 10, 20)
    assert s["P4"].units == ("all",) and s["P4"].partner == ("f06_k3", "f06_k5", "f06_k10", "f06_k10")
    assert s["P4"].feature == ("f02_k3", "f02_k5", "f02_k10", "f02_k20") and s["P4"].form == "bottom"
    assert s["P3"].units == ("3",) and s["P3"].partner == ("f20",) * 4
    assert s["f12|f14_top"].ks == (3, 5, 10) and s["f12|f14_top"].feature == ("f12",) * 3
    assert s["f12|f14_top"].partner == ("f14_k3", "f14_k5", "f14_k10") and s["f12|f14_top"].units == ("all",)
    assert s["f30_k20|f31_top"].ks == (3, 5, 10, 20) and s["f30_k20|f31_top"].units == ("2",)
    band = s["f13z_k10|f14_top"].shadows
    assert [h.sid for h in band] == ["f13pct_k10|f14_top", "f13mm_k10|f14_top"]
    assert band[0].feature == ("f13pct_k10",) * 3 and band[0].partner == s["f13z_k10|f14_top"].partner
    sweep22 = sweep.assign(passes=[False, False, False, False, True])
    s22 = {x.sid: x for x in grid.step1_series(singles.iloc[:0], written.iloc[:0], sweep22, cat)}
    assert set(s22) == {"f12|f22_bottom"} and s22["f12|f22_bottom"].uses_22 and s22["f12|f22_bottom"].ks == (None,)


# ---------------------------------------------------------------- copies and history

def synth(n_alloc=40, n_slots=900, seed=2, start2=0):
    rng = np.random.default_rng(seed)
    alloc = np.repeat(np.arange(n_alloc), n_slots)
    slot = np.tile(np.arange(n_slots), n_alloc)
    group = alloc % 2 + 1
    keep = ~((group == 2) & (slot < start2))
    alloc, slot, group = alloc[keep], slot[keep], group[keep]
    X = pd.DataFrame({"time": slot, "ALLOCATION": [f"A{a}" for a in alloc]})
    return rng, X, slot.copy(), group, slot


def test_coin_flip_copies():
    rng, X, date, group, slot = synth(n_alloc=12, n_slots=240)
    alloc = X["ALLOCATION"].to_numpy()
    signs = grid.flip_signs(alloc, group, slot, n_copies=3, seed=5)
    blk = slot // 30
    for lv, key in (("row", pd.factorize(alloc)[0] * 1000 + blk), ("cell", group * 1000 + blk), ("ts", blk)):
        s = signs[lv]
        assert s.shape == (3, len(date)) and set(np.unique(s)) == {-1, 1}
        for c in range(3):
            assert pd.Series(s[c]).groupby(key).nunique().max() == 1    # one sign per 30-slot block of the level
        assert 0.3 < (s == 1).mean() < 0.7
    assert not np.array_equal(signs["row"][0], signs["row"][1])
    x = rng.uniform(size=len(date))
    x[:5] = np.nan
    p = rng.uniform(size=len(date))
    cols, level = {"x": x, "p": p}, {"x": "row", "p": "cell"}
    src = grid.Source(cols, level, signs, 1)
    flipped = np.where(signs["row"][1] > 0, x, 1 - x)
    single = grid.GridSeries("x", "single", ("all",), (None,), ("x",), (None,))
    assert np.allclose(src.values(single, 0), flipped, equal_nan=True)
    pair = grid.GridSeries("x|p_top", "sweep", ("all",), (None,), ("x",), ("p",), "top")
    assert np.allclose(src.values(pair, 0), np.where(p > 0.5, flipped, np.nan), equal_nan=True)   # partner kept
    assert np.allclose(grid.Source(cols, level).values(single, 0), x, equal_nan=True)            # the real series


def test_b_waits_for_the_group_history():
    rng, X, date, group, slot = synth(n_alloc=8, n_slots=120, start2=50)
    y = (rng.uniform(size=len(date)) < 0.5).astype(int)
    fr = grid.Frame(date, group, y, np.arange(120), decisions=np.array([30, 40, 60, 80, 90]), window=30)
    assert fr.first_slot["2"] == 50 and fr.first_slot["1"] == 0
    assert fr.active["2"].tolist() == [False, False, False, True, True]
    assert fr.active["1"].all() and fr.active["all"].all()
    s = grid.GridSeries("x", "single", ("all", "2"), (None,), ("x",), (None,))
    src = grid.Source({"x": rng.uniform(size=len(date))}, {"x": "row"})
    lines = pd.DataFrame(grid.run_series(fr, s, src, {u: fr.windows_for(u) for u in grid.UNITS}))
    assert sorted(lines.loc[lines["unit"] == "2", "decision"]) == [80, 90]
    assert sorted(lines.loc[lines["unit"] == "all", "decision"]) == [30, 40, 60, 80, 90]


def test_f22_reads_only_the_window_targets():
    rng = np.random.default_rng(8)
    n_alloc, n_slots = 40, 1000
    alloc = np.repeat(np.arange(n_alloc), n_slots)
    slot = np.tile(np.arange(n_slots), n_alloc)
    X = pd.DataFrame({"ALLOCATION": [f"A{a}" for a in alloc], "GROUP": alloc % 2 + 1, "TS": slot,
                      "RET_1": rng.normal(size=len(alloc))})
    target = rng.normal(size=len(alloc))
    a = grid.f22_for_decision(X, target, slot, 800)
    t2 = target.copy()
    outside = (slot < 200) | (slot >= 800)
    t2[outside] = rng.normal(size=outside.sum())
    assert np.allclose(a, grid.f22_for_decision(X, t2, slot, 800), equal_nan=True)
    t3 = target.copy()
    t3[(slot >= 200) & (slot < 400)] *= -1               # block 0's targets feed blocks 1 and 2, not block 0
    b = grid.f22_for_decision(X, t3, slot, 800)
    blk0, blk1 = (slot >= 200) & (slot < 400), (slot >= 400) & (slot < 600)
    assert np.allclose(a[blk0], b[blk0], equal_nan=True) and not np.allclose(a[blk1], b[blk1], equal_nan=True)


# ---------------------------------------------------------------- end to end

def planted(sign=+1, seed=9):
    rng, X, date, group, slot = synth(n_alloc=40, n_slots=900, seed=seed)
    x1, x2 = rng.uniform(size=len(date)), rng.uniform(size=len(date))
    y = (rng.uniform(size=len(date)) < 0.5 + sign * 0.3 * (x1 - 0.5) + sign * 0.3 * (x2 - 0.5)).astype(int)
    fr = grid.Frame(date, group, y, np.arange(900), decisions=np.array([600, 700, 800, 900]), window=600)
    return rng, X, date, group, fr, {"x1": x1, "x2": x2, "noise": rng.uniform(size=len(date))}


def test_a_planted_signal_survives_and_its_copies_do_not():
    rng, X, date, group, fr, cols = planted()
    level = {c: "row" for c in cols}
    s = grid.GridSeries("x", "single", ("all", "1"), (3, 5), ("x1", "x2"), (None, None))
    windows = {u: fr.windows_for(u) for u in grid.UNITS}
    real = pd.DataFrame(grid.run_series(fr, s, grid.Source(cols, level), windows))
    assert len(real) == 8 and (real["direction_15"] == "momentum").all()
    assert (real["share_15"] >= 0.8).all() and (real["sharpe_15"] > 3).all(), real[["unit", "share_15"]]
    assert set(real["k_15"]) <= {3, 5} and (real["floor_15"] >= 1.5).all()
    signs = grid.flip_signs(X["ALLOCATION"].to_numpy(), group, date, n_copies=10, seed=11)
    cop = pd.DataFrame([l for c in range(10) for l in
                        grid.run_series(fr, s, grid.Source(cols, level, signs, c), windows, copy=c)])
    assert len(cop) == 80 and (cop["share_15"] > 0).mean() < 0.3 and cop["share_15"].mean() < 0.1
    noise = grid.GridSeries("n", "single", ("all",), (None,), ("noise",), (None,))
    nl = pd.DataFrame(grid.run_series(fr, noise, grid.Source(cols, level), windows))
    assert (nl["share_15"] > 0).sum() <= 1


def test_a_planted_reversal_is_found():
    rng, X, date, group, fr, cols = planted(sign=-1, seed=12)
    s = grid.GridSeries("x", "single", ("all",), (3, 5), ("x1", "x2"), (None, None))
    real = pd.DataFrame(grid.run_series(fr, s, grid.Source(cols, {c: "row" for c in cols}),
                                        {u: fr.windows_for(u) for u in grid.UNITS}))
    assert (real["direction_12"] == "reversal").all() and (real["sharpe_12"] > 3).all()
    assert (real["corr_12"] < 0.5).all() and (real["surv_mom_12"] == 0).all()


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
