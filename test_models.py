"""Checks for models.py on made-up data with known answers. Run: python test_models.py"""
import gc
import os
import tempfile

import numpy as np
import pandas as pd
from scipy.stats import norm

import features as ft
import models as md

RET, SVOL = ft.RET, ft.SVOL
SMALL_LGB = tuple(dict(md.LGB_PARAMS, min_data_in_leaf=20).items())
SMALL_XGB = tuple(dict(md.XGB_PARAMS, min_child_weight=5.0).items())


def small_cfg(**kw):
    base = dict(window=60, step=10, first=60, last_slot=199, history=60, prior=60, hier_min_rows=10,
                rounds=(10, 20, 40), seeds=(0, 1), threads=1, lgb=SMALL_LGB, xgb=SMALL_XGB)
    base.update(kw)
    return md.Config(**base)


def world(n_slots=200, per_group=8, joins=None, p_continue=None, seed=0):
    """Made-up rows with consistent returns: each allocation's daily return series, RET_k on slot t its return k - 1
    days back, the target its next return. joins: each group's first slot. p_continue(alloc) is the chance that the
    next return keeps today's sign. Returns (X, target, date, date_slot)."""
    rng = np.random.default_rng(seed)
    joins = joins or {3: 0, 2: 40, 1: 90}
    parts, a = [], 0
    for g, start in joins.items():
        for _ in range(per_group):
            p = 0.5 if p_continue is None else p_continue(a)
            n = n_slots - start + 21
            r = np.empty(n)
            r[0] = rng.normal(0, 0.01)
            for t in range(1, n):
                keep = rng.uniform() < p
                r[t] = abs(rng.normal(0, 0.01)) * (np.sign(r[t - 1]) or 1) * (1 if keep else -1)
            for t in range(start, n_slots):
                i = t - start + 20                                  # index of RET_1 on slot t
                parts.append(dict(TS=f"D{t:04d}", GROUP=g, ALLOCATION=f"A{a:02d}", slot=t,
                                  **{f"RET_{k}": r[i - k + 1] for k in range(1, 21)}, target=r[i + 1]))
            a += 1
    X = pd.DataFrame(parts)
    for k in range(1, 21):
        X[f"SIGNED_VOLUME_{k}"] = rng.normal(0, 1, len(X))
    X.loc[rng.uniform(size=len(X)) < 0.7, "SIGNED_VOLUME_1"] = np.nan
    X["MEDIAN_DAILY_TURNOVER"] = rng.lognormal(0, 1, len(X))
    X = X.sample(frac=1.0, random_state=1).reset_index(drop=True)      # shuffled rows, like X_train
    X["ROW_ID"] = np.arange(len(X))
    date_slot = np.arange(n_slots)
    return X, X["target"].to_numpy(), X["slot"].to_numpy(), date_slot


def world_data(cfg=None, **kw):
    cfg = cfg or small_cfg()
    X, target, date, date_slot = world(**kw)
    data, names = md.make_data(X, target, date, date_slot, cfg.last_slot)
    return data, names, X


# ---------------------------------------------------------------- the question

def test_direction_turn_label_and_calls():
    s = md.direction([0.02, -0.01, 0.0, np.nan])
    assert list(s) == [1, -1, 1, 1]
    assert np.allclose(md.turn([0.8, 0.8, 0.3], [1, -1, -1]), [0.8, 0.2, 0.7])
    assert np.isnan(md.turn([np.nan], [1])[0])
    # the label: sign(RET_1)'s call right; a target of exactly 0 is "not up"
    assert list(md.continued([0.01, -0.01, 0.01, -0.01, 0.0, 0.0], [1, 1, -1, -1, 1, -1])) == [1, 0, 0, 1, 0, 1]
    # the call: keep at 0.5 or more (and without a probability), flip below
    assert list(md.model_calls([0.6, 0.5, 0.49, np.nan, 0.2], [1, -1, 1, -1, -1])) == [1, -1, -1, -1, 1]


def test_s_columns_known_answers():
    rng = np.random.default_rng(5)
    rows = [[0.01, 0.02, -0.01, 0.0, 0.03] + list(rng.normal(0, 0.01, 15)),
            [-0.02, 0.01, 0.01, np.nan, -0.005] + list(rng.normal(0, 0.01, 15)),
            [0.0] + list(rng.normal(0, 0.01, 19))]
    X = pd.DataFrame(rows, columns=RET)
    X[SVOL] = 0.0
    X["MEDIAN_DAILY_TURNOVER"] = 1.0
    X["GROUP"], X["TS"], X["ALLOCATION"] = 1, "D0", ["A0", "A1", "A2"]
    F_all, _ = ft.compute_all(X)
    S, F = md.build_inputs(X, F_all)
    for i, r in enumerate(rows):
        r = np.asarray(r)
        sd = np.nanstd(r, ddof=1)
        s = -1 if r[0] < 0 else 1
        f23 = norm.cdf(r[0] / sd)
        assert np.isclose(S[i, 0], 0.5 + abs(f23 - 0.5))
        d25 = norm.cdf(np.nanmean(r[1:5]) / sd * 2)
        assert np.isclose(S[i, 1], 0.5 + s * (d25 - 0.5))
        assert np.isclose(S[i, 2], 0.5 + s * (F_all.loc[i, "f01"] - 0.5))
        assert S[i, 3] == s
    assert S[2, 0] == 0.5 and S[2, 3] == 1                     # a flat day: no size, counts as up
    assert F.shape == (3, 42)
    assert np.allclose(F[:, md.F_NAMES.index("group1")], 1) and np.allclose(F[:, md.F_NAMES.index("group4")], 0)
    j = md.F_NAMES.index("f05")                                 # a conditioner stays as it is
    assert np.allclose(F[:, j], F_all["f05"], equal_nan=True)
    j = md.F_NAMES.index("f12")                                 # a voting feature is turned
    assert np.allclose(F[1, j], 1 - F_all.loc[1, "f12"]) and np.allclose(F[0, j], F_all.loc[0, "f12"])


def test_f_covers_every_feature_and_27_in_group_order():
    X, _, _, _ = world(n_slots=40, per_group=3, joins={1: 0, 2: 0, 3: 0, 4: 0})
    F_all, cat = ft.compute_all(X)
    md.check_spec(cat)                                          # raises if F misses a feature or a lookback
    S, F = md.build_inputs(X, F_all)
    s = md.direction(X["RET_1"])
    for g, others in ((1, (2, 3, 4)), (2, (1, 3, 4)), (3, (1, 2, 4)), (4, (1, 2, 3))):
        m = (X["GROUP"] == g).to_numpy()
        for o, h in enumerate(others, 1):
            want = md.turn(F_all.loc[m, f"f27_h{h}"].to_numpy(), s[m])
            assert np.allclose(F[m, md.F_NAMES.index(f"f27_o{o}")], want, equal_nan=True)
    try:                                                        # a catalog without f02 at 10 days fails the check
        md.check_spec(cat[cat["name"] != "f02_k10"])
        raise AssertionError("check_spec missed f02_k10")
    except ValueError:
        pass


# ---------------------------------------------------------------- T

def test_traits_match_follow_through_and_drift_by_hand():
    cfg = small_cfg(prior=50)
    data, names, X = world_data(cfg)
    rows = np.flatnonzero((np.asarray(data.slot) >= 70) & (np.asarray(data.slot) < 130))
    ft22, drift = md.measure_traits(data, rows, cfg)
    # features.follow_through on the same rows (its pull is 600 rows; compare at that prior)
    cfg600 = small_cfg(prior=ft.FT_PRIOR_ROWS)
    ft22_600, _ = md.measure_traits(data, rows, cfg600)
    Xs = pd.DataFrame({"ALLOCATION": names[np.asarray(data.alloc)], "GROUP": np.asarray(data.group),
                       "RET_1": np.asarray(data.r1), "TS": [f"D{t}" for t in np.asarray(data.slot)]})
    mask = np.zeros(len(Xs), dtype=bool)
    mask[rows] = True
    _, table = ft.follow_through(Xs, np.asarray(data.target), mask)
    want = table.set_index("ALLOCATION")["value"].reindex(names).to_numpy()
    assert np.allclose(ft22_600, want, equal_nan=True)
    # drift by hand for one allocation: (n x own + prior x group) / (n + prior)
    a = 3
    inw = np.zeros(len(Xs), dtype=bool)
    inw[rows] = True
    mine = inw & (np.asarray(data.alloc) == a)
    grp = inw & (np.asarray(data.group) == data.alloc_group[a])
    n, own, gshare = mine.sum(), (np.asarray(data.target)[mine] > 0).mean(), (np.asarray(data.target)[grp] > 0).mean()
    assert np.isclose(drift[a], (n * own + 50 * gshare) / (n + 50))
    # an allocation with no rows in the measuring rows gets its group's values
    late = np.flatnonzero(data.alloc_group == 1)[0]             # group 1 joins at slot 90
    early = np.flatnonzero(np.asarray(data.slot) < 90)
    f2, d2 = md.measure_traits(data, early, cfg)
    assert np.isnan(f2[late]) and np.isnan(d2[late])            # its group has no rows there: no reading
    g3 = np.flatnonzero(data.alloc_group == 3)
    rows3 = early[np.asarray(data.alloc)[early] != g3[0]]
    f3, d3 = md.measure_traits(data, rows3, cfg)
    g_rows = rows3[np.asarray(data.group)[rows3] == 3]
    assert np.isclose(d3[g3[0]], (np.asarray(data.target)[g_rows] > 0).mean())


def test_fix1_blocks_use_the_other_blocks():
    cfg = small_cfg()
    data, _, _ = world_data(cfg)
    d, lo = 150, 90
    ws, we = int(data.start[lo]), int(data.start[d])
    T, ft22_w, drift_w = md.window_traits(data, ws, we, lo, d, cfg)
    slot = np.asarray(data.slot[ws:we])
    blk = (slot - lo) * 3 // (d - lo)
    assert set(np.unique(blk)) == {0, 1, 2} and (np.bincount(blk) > 0).all()
    for b in range(3):
        rows_b = np.arange(ws, we)[blk != b]
        f22, dr = md.measure_traits(data, rows_b, cfg)
        inb = np.flatnonzero(blk == b)
        a = np.asarray(data.alloc[ws:we])[inb]
        assert np.allclose(T[inb, 0], f22[a], equal_nan=True)
        assert np.allclose(T[inb, 1], md.turn(dr[a], np.asarray(data.s[ws:we])[inb]), equal_nan=True)
    whole = md.measure_traits(data, np.arange(ws, we), cfg)
    assert np.allclose(ft22_w, whole[0], equal_nan=True) and np.allclose(drift_w, whole[1], equal_nan=True)


# ---------------------------------------------------------------- the models

def test_ridge_matches_a_direct_solve():
    rng = np.random.default_rng(2)
    Z = rng.normal(0, 1, (500, 6)) * [1, 2, 3, 1, 0.5, 4] + [0.5, 0.5, 0.5, 0, 0.1, 0.5]
    Z[:, 4] = 0.3                                                # no spread: left out
    y = (Z[:, 0] + rng.normal(0, 1, 500) > 0.5).astype(float)
    rg = md.Ridge(Z, y, (100.0, 1e12))
    keep = Z.std(axis=0) > 0
    Zc = (Z[:, keep] - Z[:, keep].mean(axis=0)) / Z[:, keep].std(axis=0)
    # minimize |y - a - Zc b|^2 + 100 |b|^2 with a free: the augmented least squares
    A = np.vstack([np.column_stack([np.ones(500), Zc]), np.column_stack([np.zeros((keep.sum(), 1)),
                                                                          np.sqrt(100.0) * np.eye(keep.sum())])])
    sol = np.linalg.lstsq(A, np.concatenate([y, np.zeros(keep.sum())]), rcond=None)[0]
    assert np.allclose(rg.coef[0][keep], sol[1:]) and np.isclose(rg.const, sol[0]) and rg.coef[0][4] == 0
    assert np.allclose(rg.predict(Z, 0), sol[0] + Zc @ sol[1:])
    assert np.allclose(rg.predict(Z, 1), y.mean(), atol=1e-6)    # a huge penalty: the constant alone


def test_linear_inputs_fill_no_lean():
    S = np.array([[np.nan, 0.7, np.nan, -1.0]])
    T = np.array([[np.nan, np.nan]])
    assert np.allclose(md.linear_inputs(S, T), [[0.5, 0.7, 0.5, -1.0, 0.0, 0.5]])
    X4, z = md.hier_terms(S)
    assert np.allclose(X4, [[1.0, -1.0, 0.0, 0.2]]) and np.allclose(z, [0.0])


def hier_world(n_alloc=12, n=400, spread=0.15, seed=3):
    """Two groups; each allocation's chance of "continues" is its group's plus its own offset."""
    rng = np.random.default_rng(seed)
    alloc = np.repeat(np.arange(n_alloc), n)
    alloc_group = np.where(np.arange(n_alloc) < n_alloc // 2, 1, 2)
    group = alloc_group[alloc]
    offset = rng.normal(0, spread, n_alloc) if spread > 0 else np.zeros(n_alloc)
    s = np.where(rng.uniform(size=len(alloc)) < 0.5, -1.0, 1.0)
    S = np.column_stack([rng.uniform(0.5, 1, len(alloc)), rng.uniform(0, 1, len(alloc)), rng.uniform(0, 1, len(alloc)), s])
    p = np.clip(np.where(group == 1, 0.55, 0.45) + offset[alloc], 0.02, 0.98)
    y = (rng.uniform(size=len(alloc)) < p).astype(float)
    X4, z = md.hier_terms(S)
    return md.Hier(X4, z, y, alloc, group, alloc_group, 20), offset, p, alloc_group


def test_hier_pull_known_cases():
    # no differences at all (each allocation has the same rows): spread 0, so every allocation takes its group's numbers
    rng = np.random.default_rng(3)
    n = 300
    S1 = np.column_stack([rng.uniform(0.5, 1, n), rng.uniform(0, 1, n), rng.uniform(0, 1, n),
                          np.where(rng.uniform(size=n) < 0.5, -1.0, 1.0)])
    y1 = (rng.uniform(size=n) < 0.55).astype(float)
    X4, z = md.hier_terms(np.vstack([S1] * 4))
    hm = md.Hier(X4, z, np.concatenate([y1] * 4), np.repeat(np.arange(4), n), np.ones(4 * n, dtype=int),
                 np.ones(4, dtype=int), 20)
    assert hm.has.all() and np.allclose(hm.spread2[1], 0)
    assert np.allclose(hm.numbers(1.0), hm.beta_g[np.ones(4, dtype=int)])
    # large real differences and many rows: each allocation keeps nearly all of its own constant
    hm, offset, p, alloc_group = hier_world(spread=0.2, n=3000)
    nums = hm.numbers(1.0)
    assert np.corrcoef(nums[:, 0], hm.own[:, 0])[0, 1] > 0.99
    keep = hm.spread2[alloc_group, 0] / (hm.spread2[alloc_group, 0] + hm.noise2[:, 0])
    assert keep.min() > 0.8
    # the exact formula, and halving or doubling the spread
    for mult in (0.5, 2.0):
        tau2 = hm.spread2[alloc_group] * mult ** 2
        want = hm.beta_g[alloc_group] + tau2 / (tau2 + hm.noise2) * (hm.own - hm.beta_g[alloc_group])
        assert np.allclose(hm.numbers(mult), want)
    # an allocation with too few rows takes its group's numbers
    hm2 = md.Hier(np.ones((30, 4)) * [1, 1, 0, 0], np.zeros(30), np.ones(30), np.repeat([0, 1], [25, 5]),
                  np.ones(30, dtype=int), np.array([1, 1]), 20)
    assert not hm2.has[0] and not hm2.has[1]                     # 25 rows, but s never varies: not well posed
    assert np.allclose(hm2.numbers(1.0)[1], hm2.beta_g[1])


def test_tree_rounds_come_from_one_long_fit():
    rng = np.random.default_rng(4)
    X = rng.normal(0, 1, (600, 5)).astype(np.float32)
    X[rng.uniform(size=X.shape) < 0.1] = np.nan
    y = (np.nan_to_num(X[:, 0]) + rng.normal(0, 1, 600) > 0).astype(float)
    names = [f"c{i}" for i in range(5)]
    long_cfg, short_cfg = small_cfg(rounds=(10, 20, 40)), small_cfg(rounds=(20,))
    for fit, predict in ((md.fit_lgbm, md.predict_lgbm), (md.fit_xgb, md.predict_xgb)):
        long = fit(X, y, long_cfg, names)
        short = fit(X, y, short_cfg, names)
        a, b = predict(long, X, 20, long_cfg), predict(short, X, 20, short_cfg)
        assert np.allclose(a, b, rtol=0, atol=1e-12), fit.__name__
        assert not np.allclose(predict(long, X, 40, long_cfg), a)
        again = predict(fit(X, y, long_cfg, names), X, 40, long_cfg)     # same seeds: same fit
        assert np.allclose(again, predict(long, X, 40, long_cfg), rtol=0, atol=1e-12)


# ---------------------------------------------------------------- one decision

def test_late_groups_get_calls_only_with_history():
    cfg = small_cfg()
    data, _, _ = world_data(cfg)
    assert list(data.first_slot[1:4]) == [90, 40, 0]
    for d, want in ((100, {3, 2}), (140, {3, 2}), (150, {3, 2, 1})):
        r = md.run_decision(data, d, "600", cfg, models=("ridge",))
        called = set(np.unique(np.asarray(data.group)[r["rows"]]))
        assert called == want, (d, called)
        assert (np.asarray(data.slot)[r["rows"]] >= d).all() and (np.asarray(data.slot)[r["rows"]] < d + 10).all()
        assert r["n_train"] == int(data.start[d] - data.start[d - 60])
    r = md.run_decision(data, 150, "all", cfg, models=("ridge",))
    assert r["n_train"] == int(data.start[150])                 # "all": every slot before the decision


def test_no_target_after_the_decision_is_read():
    cfg = small_cfg()
    X, target, date, date_slot = world()
    d = 120
    data, _ = md.make_data(X, target, date, date_slot, cfg.last_slot)
    scrambled = np.where(X["slot"].to_numpy() >= d, np.random.default_rng(9).normal(0, 0.01, len(X)), target)
    data2, _ = md.make_data(X, scrambled, date, date_slot, cfg.last_slot)
    for window in ("600", "all"):
        a = md.run_decision(data, d, window, cfg)
        b = md.run_decision(data2, d, window, cfg)
        assert np.array_equal(a["rows"], b["rows"])
        for m in md.MODELS:
            assert np.array_equal(a["probs"][m], b["probs"][m]), (window, m)


def test_decay_matches_the_live_calls_and_planted_signal_is_found():
    cfg = small_cfg()
    reverting = lambda a: 0.3 if a % 2 else 0.7                 # odd allocations revert, even ones continue
    data, names, _ = world_data(cfg, p_continue=reverting, seed=11)
    odd = np.array([int(n[1:]) % 2 == 1 for n in names])        # the made-up allocation numbers, not the codes
    flips_on_reverting, live_excess = [], {m: [] for m in md.MODELS}
    for d in cfg.decisions():
        r = md.run_decision(data, d, "600", cfg)
        rows = r["rows"]
        lab = np.asarray(data.label)[rows].astype(float)
        dates = np.asarray(data.date)[rows]
        for m in md.MODELS:
            p = r["probs"][m][md.WRITTEN]
            flip = p < 0.5
            # the decay's first dates are the live calls: the same daily excess
            date0, e = r["decay"][m]
            for dt in np.unique(dates):
                k = dates == dt
                want = np.sum(flip[k] * 2 * (1 - 2 * lab[k])) / data.n_date[dt]
                assert np.isclose(e[dt - date0], want)
            live_excess[m].append(np.sum(flip * 2 * (1 - 2 * lab)) / np.sum(data.n_date[np.unique(dates)]))
            if m == "hier":
                flips_on_reverting.append(np.mean(odd[np.asarray(data.alloc)[rows][flip]]) if flip.any() else 1)
    for m in md.MODELS:
        assert np.mean(live_excess[m]) > 0.05, (m, np.mean(live_excess[m]))
    assert np.mean(flips_on_reverting) > 0.8, np.mean(flips_on_reverting)     # chance would be 0.5


def test_worker_path_gives_the_same_answer():
    cfg = small_cfg()
    data, _, _ = world_data(cfg)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        md.save_data(data, folder)
        md._init(folder)
        a = md._task(130, "all", cfg)
        md._DATA = None
        gc.collect()                                            # let Windows close the memory-mapped files
        assert len(os.listdir(folder)) == len(md.fields(md.Data))   # one file per field, none overwritten
    b = md.run_decision(data, 130, "all", cfg)
    for m in md.MODELS:
        assert np.array_equal(a["probs"][m], b["probs"][m])


# ---------------------------------------------------------------- the extra tries (13 Dec)

def test_windows_by_name():
    cfg = small_cfg()                                           # "600" is cfg.window: 60 slots here
    assert cfg.window_start(100, "600") == 40 and cfg.window_start(30, "600") == 0
    assert cfg.window_start(100, "all") == 0
    assert cfg.window_start(100, "20") == 80 and cfg.window_start(100, "120") == 0
    assert cfg.window_start(150, "120") == 30
    dev = md.Config()
    assert dev.window_start(2007, "600") == 1407 and dev.window_start(2007, "20") == 1987
    assert dev.window_start(2007, "120") == 1887 and dev.window_start(2007, "all") == 0
    try:
        cfg.window_start(100, "six hundred")
        raise AssertionError("an unknown window must stop")
    except ValueError:
        pass


def test_short_windows_read_only_their_own_slots():
    cfg = small_cfg()
    X, target, date, date_slot = world()
    slot = X["slot"].to_numpy()
    d = 150
    data, _ = md.make_data(X, target, date, date_slot, cfg.last_slot)
    models = ("ridge", "hier", "ens")
    for window, n in (("20", 20), ("120", 120)):
        outside = (slot < d - n) | (slot >= d)
        scrambled = np.where(outside, np.random.default_rng(5).normal(0, 0.01, len(X)), target)
        data2, _ = md.make_data(X, scrambled, date, date_slot, cfg.last_slot)
        a = md.run_decision(data, d, window, cfg, models=models)
        b = md.run_decision(data2, d, window, cfg, models=models)
        assert a["n_train"] == int(data.start[d] - data.start[d - n])
        assert np.array_equal(a["rows"], b["rows"])
        for m in models:
            assert np.array_equal(a["probs"][m], b["probs"][m]), (window, m)
        inside = np.where(~outside, np.random.default_rng(6).normal(0, 0.01, len(X)), target)
        data3, _ = md.make_data(X, inside, date, date_slot, cfg.last_slot)
        c = md.run_decision(data3, d, window, cfg, models=("ridge",))
        assert not np.array_equal(a["probs"]["ridge"], c["probs"]["ridge"])     # the window's own targets count


def test_the_blend_averages_ridge_and_hier_paired_by_pull():
    cfg = small_cfg()
    assert cfg.settings("ens") == ((100.0, 2.0), (1000.0, 1.0), (10000.0, 0.5))
    assert [md.setting_label("ens", v) for v in cfg.settings("ens")] == [
        "penalty 100, spread x2", "penalty 1,000, spread x1", "penalty 10,000, spread x0.5"]
    reverting = lambda a: 0.3 if a % 2 else 0.7
    data, _, _ = world_data(cfg, p_continue=reverting, seed=11)
    for d, window in ((130, "120"), (150, "600")):
        r = md.run_decision(data, d, window, cfg, models=("ridge", "hier", "ens"))
        alone = md.run_decision(data, d, window, cfg, models=("ridge", "hier"))
        for m in ("ridge", "hier"):                             # the blend leaves its two models as they are
            assert np.array_equal(r["probs"][m], alone["probs"][m]) and np.array_equal(r["decay"][m][1],
                                                                                        alone["decay"][m][1])
        pr, ph, pe = (r["probs"][m].astype(float) for m in ("ridge", "hier", "ens"))
        for k, (i, j) in enumerate(md.ENS_PAIRS):
            assert np.allclose(pe[k], (pr[i] + ph[j]) / 2, atol=1e-6), k
        w = md.WRITTEN
        assert (pe[w][(pr[w] < 0.5) & (ph[w] < 0.5)] < 0.5).all()           # both flip: the blend flips
        assert (pe[w][(pr[w] >= 0.5) & (ph[w] >= 0.5)] >= 0.5).all()        # neither: it keeps sign(RET_1)
        rows = r["rows"]
        lab = np.asarray(data.label)[rows].astype(float)
        dates = np.asarray(data.date)[rows]
        date0, e = r["decay"]["ens"]
        flip = r["probs"]["ens"][w] < 0.5
        for dt in np.unique(dates):                             # its decay starts with its own live calls
            k = dates == dt
            assert np.isclose(e[dt - date0], np.sum(flip[k] * 2 * (1 - 2 * lab[k])) / data.n_date[dt])
        items = {i: v for m, i, v in r["fits"] if m == "ens"}
        assert np.isclose(items["agree_live"], np.mean((pr[w] < 0.5) == (ph[w] < 0.5)), atol=1e-6)
    try:
        md.run_decision(data, 130, "120", cfg, models=("ridge", "ens"))
        raise AssertionError("the blend without hier must stop")
    except ValueError:
        pass


def test_the_check_against_the_12_dec_run():
    cfg = small_cfg()
    data, _, _ = world_data(cfg)
    results = [md.run_decision(data, d, "600", cfg, models=("ridge", "hier")) for d in cfg.decisions()]
    n = len(data.slot)
    P = {tr: np.full((3, n), np.nan, np.float32) for tr in md.EXTRA_CHECKS}
    for r in results:
        for m, probs in r["probs"].items():
            P[f"{m}_600"][:, r["rows"]] = probs
    ex = md.Exam(data, cfg)
    daily = pd.DataFrame({f"{tr}_{k}": ex.metrics(P[tr][k][ex.rows])[1] for tr in md.EXTRA_CHECKS for k in range(3)})
    decay = md.decay_table(results, data, cfg)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        np.savez_compressed(os.path.join(folder, "probs.npz"), row_id=np.asarray(data.row_id), **P)
        got = md.same_as_12dec(P, data, ex, daily, decay, decay, folder)
        assert all(v == 0.0 for c in got.values() for v in c.values())
        off = {tr: p.copy() for tr, p in P.items()}
        k = int(np.flatnonzero(np.isfinite(off["ridge_600"][md.WRITTEN]))[0])
        off["ridge_600"][md.WRITTEN, k] += 1e-3
        for bad in (dict(P=off), dict(old_daily=daily.assign(hier_600_0=daily["hier_600_0"] + 1e-6)),
                    dict(old_decay=decay.assign(excess=decay["excess"] + 1e-6))):
            args = dict(P=P, data=data, ex=ex, old_daily=daily, decay=decay, old_decay=decay, cache_12dec=folder)
            args.update(bad)
            try:
                md.same_as_12dec(**args)
                raise AssertionError(f"a difference must stop the run: {list(bad)}")
            except ValueError:
                pass
        gc.collect()


# ---------------------------------------------------------------- the exam

def tiny_data(slot, date, group, target, ret1):
    n = len(slot)
    s = md.direction(ret1)
    date_slot = np.array(sorted(set(zip(date, slot))))[:, 1]
    return md.Data(row_id=np.arange(n), slot=np.asarray(slot), date=np.asarray(date), group=np.asarray(group),
                   alloc=np.arange(n), r1=np.asarray(ret1, float), target=np.asarray(target, float),
                   label=md.continued(target, s), s=s, S=np.zeros((n, 4)), F=np.zeros((n, 42), np.float32),
                   n_date=np.bincount(date), date_slot=date_slot, alloc_group=np.asarray(group),
                   first_slot=np.zeros(5, int), start=np.searchsorted(slot, np.arange(max(slot) + 2)))


def test_exam_numbers_by_hand():
    # two graded dates (slots 0 and 1), four rows each
    slot = [0, 0, 0, 0, 1, 1, 1, 1]
    date = slot
    group = [1, 1, 2, 2, 1, 1, 2, 2]
    target = [0.01, -0.01, 0.01, 0.01, -0.02, 0.01, -0.01, 0.01]
    ret1 = [0.01, 0.01, -0.01, 0.01, 0.01, 0.01, -0.01, -0.01]
    data = tiny_data(slot, date, group, target, ret1)
    ex = md.Exam(data, small_cfg(first=0, last_slot=1))
    # sign(RET_1): date 0 right on rows 0 and 3 (2 of 4) -> 0; date 1 right on rows 5 and 6 (2 of 4) -> 0
    assert np.allclose(ex.base_daily, [0.0, 0.0])
    # always 1: date 0 three ups of four -> +0.5; date 1 two of four -> 0
    assert np.allclose(ex.a1_daily, [0.5, 0.0])
    p = np.array([0.9, 0.1, 0.9, 0.1, 0.1, 0.9, 0.9, 0.2])     # flips rows 1, 3, 4 and 7
    m, e = ex.metrics(p)
    # the calls: row 0 up (right), 1 down (right), 2 down (wrong), 3 down (wrong) -> date 0: 2 of 4, P&L 0;
    # row 4 down (right), 5 up (right), 6 down (right), 7 up (right) -> date 1: 4 of 4, P&L +1
    assert np.allclose(e, [0.0, 1.0])
    assert np.isclose(m["acc"], 6 / 8) and np.isclose(m["points"], 100 * (6 / 8 - 4 / 8))
    assert np.isclose(m["flipped"], 0.5) and np.isclose(m["flips_right"], 0.75)
    # group 1 (rows 0, 1, 4, 5): 4 of 4 against sign(RET_1)'s 2; group 2 (rows 2, 3, 6, 7): 2 of 4 against 2
    assert np.isclose(m["points_g1"], 50.0) and np.isclose(m["points_g2"], 0.0)
    sh, t = md.sharpe_t(np.array([0.0, 1.0]))
    assert np.isclose(m["sharpe_excess"], sh) and np.isclose(m["t_excess"], t)
    assert np.isclose(sh, 0.5 / np.std([0.0, 1.0], ddof=1) * np.sqrt(252))
    assert md.sharpe_t(np.zeros(5)) == (0.0, 0.0)


def test_placebo_signs_and_the_bar_over_all_tries():
    slot = np.arange(0, 300)
    sg = md.placebo_signs(slot, n=50, seed=1)
    blocks = slot // 30
    for b in np.unique(blocks):
        col = sg[:, blocks == b]
        assert (col == col[:, :1]).all()                         # one sign per 30-slot block
    rng = np.random.default_rng(0)
    strong = np.stack([rng.normal(0.02, 0.01, 300) for _ in range(3)])
    none = np.stack([rng.normal(0.0, 0.01, 300) for _ in range(3)])
    zero = np.zeros((3, 300))
    best_one = md.placebo_best({"none": none}, slot, n=200, seed=2)
    best_two = md.placebo_best({"none": none, "strong": strong}, slot, n=200, seed=2)
    assert (best_two >= best_one - 1e-12).all()                  # every logged try can only raise the bar
    lines = []
    for tr, E in (("ridge_600", strong), ("ridge_all", none), ("hier_600", zero)):
        for k in range(3):
            sh, t = md.sharpe_t(E[k])
            lines.append({"try": tr, "setting_index": k, "setting": str(k), "sharpe_excess": sh, "t_excess": t})
    old = md.TRIES
    md.TRIES = ("ridge_600", "ridge_all", "hier_600")
    try:
        verdict, best = md.judge(pd.DataFrame(lines), {"ridge_600": strong, "ridge_all": none, "hier_600": zero},
                                 slot)
    finally:
        md.TRIES = old
    v = verdict.set_index("try")
    assert v.loc["ridge_600", "passes"] and not v.loc["ridge_all", "passes"] and not v.loc["hier_600", "passes"]
    assert v.loc["hier_600", "floor"] == 0.0 and v.loc["hier_600", "t_floor"] == 0.0
    assert np.isclose(v.loc["ridge_600", "floor"], min(md.sharpe_t(e)[0] for e in strong))


def test_decay_bands():
    cfg = small_cfg(last_slot=40)
    data = tiny_data(list(range(41)), list(range(41)), [1] * 41, [0.01] * 41, [0.01] * 41)
    e = np.arange(31, dtype=float) / 100                          # decision 10: dates 10..40
    old = md.BAND
    md.BAND = 10
    try:
        dec = md.decay_table([dict(d=10, window="600", decay={"ridge": (10, e)})], data, cfg)
    finally:
        md.BAND = old
    # bands 0-9, 10-19, 20-29 are whole (slots 10..39); band 30 (slot 40 only) is not
    assert list(dec["band"]) == [0, 1, 2]
    assert np.allclose(dec["points"], [50 * e[0:10].mean(), 50 * e[10:20].mean(), 50 * e[20:30].mean()])


def test_try_log_and_daily_file():
    cfg = small_cfg()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "tries.csv")
        log = md.update_log(path, cfg, "abc", "t1")
        assert list(log["try"]) == list(md.TRIES) and (log["runs"] == "1").all()
        log = md.update_log(path, cfg, "def", "t2")
        assert (log["runs"] == "2").all() and (log["first_run"] == "t1").all() and (log["code_sha256"] == "def").all()
        try:
            md.update_log(path, small_cfg(penalties=(10.0, 1000.0, 10000.0)), "x", "t3")
            raise AssertionError("a changed try must stop the run")
        except ValueError:
            pass
        # a try that is no longer run keeps its line and its daily columns
        lines = pd.read_csv(path, dtype=str)
        extra = lines.iloc[:1].assign(**{"try": "old_try"})
        pd.concat([lines, extra]).to_csv(path, index=False)
        log = md.update_log(path, cfg, "ghi", "t4")
        assert "old_try" in set(log["try"])
        ex = type("Ex", (), {})()
        ex.slot, ex.cnt, ex.base_daily, ex.a1_daily = np.arange(3), np.ones(3), np.zeros(3), np.zeros(3)
        dpath = os.path.join(folder, "daily.csv")
        first = md.daily_frame(dpath, np.array(["a", "b", "c"]), ex, {"old_try": np.ones((3, 3))})
        first.to_csv(dpath, index=False)
        second = md.daily_frame(dpath, np.array(["a", "b", "c"]), ex, {"ridge_600": np.zeros((3, 3))})
        assert {"old_try_0", "old_try_1", "old_try_2", "ridge_600_1"} <= set(second.columns)
        E = md.logged_excess(second, log)
        assert "old_try" in E and E["old_try"].shape == (3, 3)


def test_extra_tries_join_the_log_and_the_judge():
    cfg = small_cfg()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "tries.csv")
        md.update_log(path, cfg, "abc", "t1")
        log = md.update_log(path, cfg, "def", "t2", tries=md.EXTRA_TRIES)
        assert list(log["try"]) == list(md.TRIES) + list(md.EXTRA_TRIES)
        assert (log[log["try"].isin(md.TRIES)]["runs"] == "1").all()            # the 12 Dec tries are not rerun
        ens = log.set_index("try").loc["ens_600"]
        assert ens["model"] == "ens" and ens["window"] == "600" and ens["written"] == "penalty 1,000, spread x1"
        assert ens["settings"] == "penalty 100, spread x2 / penalty 1,000, spread x1 / penalty 10,000, spread x0.5"
        assert log.set_index("try").loc["ridge_20", "window"] == "20"
        try:
            md.update_log(path, small_cfg(spreads=(0.25, 1.0, 4.0)), "x", "t3", tries=md.EXTRA_TRIES)
            raise AssertionError("a changed extra try must stop the run")
        except ValueError:
            pass
    slot = np.arange(300)
    rng = np.random.default_rng(4)
    E = {"ridge_600": np.stack([rng.normal(0.02, 0.01, 300) for _ in range(3)]),
         "ens_120": np.stack([rng.normal(0.0, 0.01, 300) for _ in range(3)])}
    lines = [{"try": tr, "setting_index": k, "setting": str(k), "sharpe_excess": md.sharpe_t(E[tr][k])[0],
              "t_excess": md.sharpe_t(E[tr][k])[1]} for tr in E for k in range(3)]
    v, _ = md.judge(pd.DataFrame(lines), E, slot, tries=["ens_120", "ridge_600"])
    assert list(v["try"]) == ["ens_120", "ridge_600"]
    assert list(v["model"]) == ["ens", "ridge"] and list(v["window"]) == ["120", "600"]
    v = v.set_index("try")
    assert v.loc["ridge_600", "passes"] and not v.loc["ens_120", "passes"]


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
