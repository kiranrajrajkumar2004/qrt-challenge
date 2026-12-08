"""Checks for the walk-forward on made-up data with known answers (and on the real date order, which
holds no returns or targets). Run: python test_walkforward.py"""
import os

import numpy as np
import pandas as pd

import book as bk
import features as ft
import pairs as pr
import scoring as sc
import solo
import walkforward as wf
from test_book import reading
from test_features import synth as synth_rows
from test_scoring import aligned, synth

MOM, REV = sc.MOMENTUM, sc.REVERSAL


# ---------------------------------------------------------------- windows never touch their fold

def test_real_windows_are_the_written_ones():
    """On qrt_date_order.csv: the four windows are CLAUDE.md's, and none holds a day of its fold or later."""
    order = pd.read_csv(os.path.join(sc.HERE, "qrt_date_order.csv"))
    dates = order[order["block"] == "dev"].sort_values(["time", "TS"]).reset_index(drop=True)
    want = {0: (596, 1195), 1: (796, 1395), 2: (996, 1595), 3: (1196, 1795)}
    for f, (lo, hi) in want.items():
        assert wf.window_bounds(dates, f) == (lo, hi)
        start = dates.loc[dates["fold"] == f, "time"].min()
        inside = dates[(dates["time"] >= lo) & (dates["time"] <= hi)]
        assert inside["time"].max() < start - sc.EMBARGO_DAYS
        assert not inside["fold"].isin([g for g in sc.FOLDS if g >= f]).any()
        assert hi - lo + 1 == wf.WINDOW_DAYS


def long_dev(n_dates=1500, per_cell=2, seed=0):
    """Made-up dev data: dates at times 0..n_dates-1, the last 400 in four folds of 100."""
    rng = np.random.default_rng(seed)
    groups = (1, 2, 3, 4)
    ts = np.repeat(np.arange(n_dates), len(groups) * per_cell)
    X = pd.DataFrame({"TS": [f"D{t:05d}" for t in ts], "GROUP": np.tile(np.repeat(groups, per_cell), n_dates),
                      "RET_1": rng.normal(size=len(ts))})
    t = np.arange(n_dates)
    fold = np.where(t >= n_dates - 400, (t - (n_dates - 400)) // 100, -1)
    order = pd.DataFrame({"TS": [f"D{i:05d}" for i in t], "time": t, "fold": fold})
    return sc.make_dev(X, rng.normal(size=len(X)), order)


def test_window_view_scores_only_its_days():
    dev = long_dev()
    for f in sc.FOLDS:
        lo, hi = wf.window_bounds(dev.dates, f)
        w = sc.window(dev, lo, hi)
        wf.check_window(dev, w, f)                                     # raises if a fold or later day is inside
        t = dev.X["time"].to_numpy()
        assert np.array_equal(w.in_folds, (t >= lo) & (t <= hi))
        start = dev.dates.loc[dev.dates["fold"] == f, "time"].min()
        assert t[w.in_folds].max() == start - 21 and (dev.fold[w.in_folds] < f).all()
        blocks = w.dates.loc[w.dates["fold"] >= 0].groupby("fold")["time"].agg(["min", "max", "size"])
        assert blocks["size"].tolist() == [200, 200, 200] and blocks["min"].tolist() == [lo, lo + 200, lo + 400]
        half = w.dates.loc[w.dates["fold"] >= 0].groupby("half")["time"].agg(["min", "max"])
        assert half["max"].tolist() == [lo + 299, hi]
    bad = sc.window(dev, 900, 1105)                                    # reaches fold 0 (starts at 1100) minus 20
    try:
        wf.check_window(dev, bad, 0)
    except AssertionError:
        pass
    else:
        raise AssertionError("a window reaching into the embargo was not caught")


# ---------------------------------------------------------------- the window gates match the old fold gates

def golden_cases():
    """The made-up strategies the old fold gates were recorded on (before the walk-forward change)."""
    dev = synth(n_dates=160, per_cell=12, seed=41)
    rng = np.random.default_rng(1041)
    row = np.clip(0.5 + 0.08 * (aligned(dev, 0.56, 41) - 0.5) + rng.normal(0, 0.2, len(dev.y)), 0, 1)
    cell = dev.date * 16 + dev.group
    up = pd.Series(dev.y).groupby(cell).transform("mean").to_numpy()
    date_level = np.clip(0.5 + 0.6 * (up - 0.5) + rng.normal(0, 0.05, 160)[dev.date], 0, 1)
    calls = (rng.uniform(size=len(dev.y)) < 0.55).astype(np.int8)
    return dev, {"row": dict(x=row, direction=MOM), "row_rev": dict(x=row, direction=REV),
                 "date": dict(x=date_level, direction=MOM), "calls": dict(calls=calls)}


GATE_NAMES = ("gate_direction", "gate_zero_calls_right", "gate_ones_beat_base", "gate_zeros_beat_base",
              "gate_low_beta", "gate_null", "gate_halves")
# Recorded with scoring.py as committed on branch steps-2-4-findings (3bf788b), draws=2000.
OLD = {
    "row": dict(accuracy=0.5045572916666666, sharpe=1.097652555543207, t=0.8746304916628338, excess_t=1.1081947405176291, corr_always1=0.05026099102921007, share_1=0.5044270833333333, null_p=0.10044977511244378, half_01_sharpe=-0.9180659271374269, half_23_sharpe=3.616833709891259,
                gates=(False, True, True, True, True, False, False),
                fold_mean=(-0.019791666666666666, 0.0031249999999999945, 0.026041666666666675, 0.027083333333333338, 0.009114583333333334)),
    "row_rev": dict(accuracy=0.4954427083333333, sharpe=-1.0976525555432066, t=-0.8746304916628335, excess_t=-0.09881557992769131, corr_always1=-0.050260991029210125, share_1=0.49557291666666664, null_p=0.9215392303848076, half_01_sharpe=0.9180659271374262, half_23_sharpe=-3.6168337098912566,
                    gates=(False, False, False, False, True, False, False),
                    fold_mean=(0.019791666666666666, -0.0031250000000000054, -0.02604166666666665, -0.027083333333333327, -0.00911458333333333)),
    "date": dict(accuracy=0.596484375, sharpe=27.660501669255463, t=22.040415295757256, excess_t=13.23750758726662, corr_always1=-0.11691273742476742, share_1=0.459375, null_p=0.00819672131147541, half_01_sharpe=31.66979686196535, half_23_sharpe=24.556988869664945,
                 gates=(True, True, True, True, True, True, True),
                 fold_mean=(0.2010416666666667, 0.19375, 0.18229166666666669, 0.19479166666666667, 0.19296875)),
    "calls": dict(accuracy=0.4979166666666667, sharpe=-0.4457696415178453, t=-0.355197752476577, excess_t=0.217261305215666, corr_always1=0.09104514463701044, share_1=0.5420572916666667, null_p=0.6701649175412294, half_01_sharpe=1.3360186277890285, half_23_sharpe=-2.410401822302159,
                  gates=(False, True, False, False, True, False, False),
                  fold_mean=(-0.021875000000000002, 0.04791666666666668, -0.029166666666666664, -0.013541666666666665, -0.004166666666666663)),
}


def same_as_old(res, old):
    s = res["summary"]
    for k in ("accuracy", "sharpe", "t", "excess_t", "corr_always1", "share_1", "null_p", "half_01_sharpe", "half_23_sharpe"):
        assert np.isclose(s[k], old[k], rtol=1e-12, atol=1e-12), k
    assert tuple(s[g] for g in GATE_NAMES) == old["gates"]
    assert s["gates_total"] == 7 and s["gates_passed"] == sum(old["gates"])
    assert np.allclose(res["folds"]["mean"], old["fold_mean"], rtol=1e-12, atol=1e-12)


def test_window_gates_match_old_fold_gates():
    """The four folds as loaded, and a window whose four blocks and halves are those folds, both give
    exactly what the old fold code gave on the same made-up data."""
    dev, cases = golden_cases()
    as_window = sc.window(dev, 0, 159, blocks=4)                      # blocks = the four folds, halves = 0-1 | 2-3
    assert np.array_equal(as_window.fold, dev.fold) and as_window.segments == sc.FOLDS
    for name, kw in cases.items():
        same_as_old(sc.evaluate(dev, draws=2000, **kw), OLD[name])
        same_as_old(sc.evaluate(as_window, draws=2000, **kw), OLD[name])


def test_three_block_window_gates_by_hand():
    """In a 3-block window, direction must hold in each 200-day block and halves split at 300 days."""
    dev = long_dev(seed=3)
    w = sc.window(dev, 300, 899)
    m = w.in_folds
    t = dev.X["time"].to_numpy()
    # a strategy right on blocks 0 and 2, wrong on block 1 (so direction fails), and an all-right one
    right_02 = np.where((t >= 500) & (t < 700), 1 - dev.y, dev.y).astype(np.int8)
    for calls, direction_ok in ((right_02, False), (dev.y.astype(np.int8), True)):
        r = sc.evaluate(w, calls=calls, draws=200)
        dl = r["daily"]
        assert len(dl) == 600 and set(dl["fold"]) == {0, 1, 2}
        block_mean = dl.groupby("fold")["pnl"].mean()
        assert r["summary"]["gate_direction"] == direction_ok == bool((block_mean > 0).all())
        first, second = dl[dl["time"] < 600]["pnl"], dl[dl["time"] >= 600]["pnl"]
        assert len(first) == len(second) == 300
        a, b = sc.stats(first.to_numpy())["sharpe"], sc.stats(second.to_numpy())["sharpe"]
        assert np.isclose(r["summary"]["half_01_sharpe"], a, equal_nan=True)
        assert np.isclose(r["summary"]["half_23_sharpe"], b, equal_nan=True)
        assert np.isclose(r["summary"]["accuracy"], np.mean(calls[m] == dev.y[m]))


# ---------------------------------------------------------------- 60/40

def test_balance_share_and_gate():
    dev = synth(n_dates=40, per_cell=5, seed=7)
    n = len(dev.y)
    pattern = np.array([0.9, 0.8, 0.7, 0.2, 0.5, 0.5, np.nan, 0.6])     # 4 up votes, 1 down, 2 zero, 1 none
    x = np.resize(pattern, n)
    assert np.isclose(sc.balance(dev, x, MOM), 4 / 5) and np.isclose(sc.balance(dev, x, REV), 1 / 5)
    calls = np.resize(np.array([1, 1, 0, 0, 1], np.int8), n)
    assert np.isclose(sc.balance(dev, calls=calls), np.mean(calls[dev.in_folds]))
    t = sc.fold_table(dev, sc.feature_calls(x, MOM))
    h = {"gate_halves": True}
    for share, ok in ((0.40, True), (0.60, True), (0.5, True), (0.399, False), (0.601, False), (np.nan, False)):
        assert sc.gates(t, 0.01, h, balance_share=share)["gate_balance"] == ok
    assert "gate_balance" not in sc.gates(t, 0.01, h)
    with_gate = sc.evaluate(dev, x=x, direction=MOM, draws=100, balance_gate=True)["summary"]
    without = sc.evaluate(dev, x=x, direction=MOM, draws=100)["summary"]
    assert with_gate["gates_total"] == 8 and not with_gate["gate_balance"] and without["gates_total"] == 7
    assert np.isclose(with_gate["balance"], 0.8) and np.isclose(without["balance"], 0.8)


# ---------------------------------------------------------------- all presets

def preset_picks():
    rows = []
    for fam, passed, direction in (("f04pct", True, MOM), ("f04z", True, MOM), ("f04mm", True, MOM),
                                   ("f13pct", True, REV), ("f13z", True, REV), ("f13mm", False, REV),
                                   ("f12", True, MOM), ("f07", False, MOM)):
        rows.append({"family": fam, "group": "all", "passed": passed, "direction": direction})
        rows.append({"family": fam, "group": 4, "passed": True, "direction": REV if fam == "f04mm" else direction})
    return pd.DataFrame(rows)


def test_all_presets_gate_for_solo():
    p = solo.apply_presets(preset_picks()).set_index(["family", "group"])
    # group set all: idea 4 passes (all three, one direction) -> only f04z joins the book
    assert p.loc[("f04pct", "all"), "idea_passed"] and p.loc[("f04mm", "all"), "idea_passed"]
    assert p.loc[("f04z", "all"), "joins_book"]
    assert not p.loc[("f04pct", "all"), "joins_book"] and not p.loc[("f04mm", "all"), "joins_book"]
    # idea 13 fails because one preset fails, so even the passing z-score stays out
    assert not p.loc[("f13z", "all"), "idea_passed"] and not p.loc[("f13z", "all"), "joins_book"]
    # group 4: all pass, but f04mm picked the other direction -> idea 4 fails there
    assert not p.loc[("f04z", 4), "joins_book"] and p.loc[("f13z", 4), "joins_book"]
    # other families: joins_book is passed
    assert p.loc[("f12", "all"), "joins_book"] and not p.loc[("f07", "all"), "joins_book"]


def test_all_presets_gate_for_sweep_pairs():
    rows = []
    for col, joins, direction in (("f04pct_k10", True, MOM), ("f04z_k5", True, MOM), ("f04mm_k5", True, MOM),
                                  ("f13pct_k5", True, MOM), ("f13z_k5", True, MOM), ("f13mm_k20", False, MOM),
                                  ("f11_k20", True, MOM)):
        rows.append({"feature_col": col, "group": "all", "cond": "f20", "half": "top", "joins": joins, "direction": direction})
    t = pr.presets_rule(pd.DataFrame(rows)).set_index("feature_col")
    assert t.loc["f04z_k5", "joins_book"] and not t.loc["f04pct_k10", "joins_book"] and not t.loc["f04mm_k5", "joins_book"]
    assert not t.loc["f13z_k5", "joins_book"] and t.loc["f11_k20", "joins_book"]


# ---------------------------------------------------------------- follow-through (22)

def ft_data(seed=5):
    """Two groups of three allocations over 60 dates. In group 1: A0 follows through, A1 reverses, A2 is
    noise; group 2 is noise. A5 has no rows in the window (the first 40 dates)."""
    rng = np.random.default_rng(seed)
    parts, targets = [], []
    for d in range(60):
        r1 = rng.normal(0, 1, 6)
        tg = rng.normal(0, 1, 6)
        tg[0] += 0.8 * r1[0]
        tg[1] -= 0.8 * r1[1]
        keep = np.arange(6) if d >= 40 else np.arange(5)
        parts.append(pd.DataFrame({"TS": f"D{d:03d}", "ALLOCATION": [f"A{i}" for i in keep],
                                   "GROUP": [1, 1, 1, 2, 2, 2][:len(keep)], "RET_1": r1[keep]}))
        targets.append(tg[keep])
    X = pd.concat(parts, ignore_index=True)
    return X, np.concatenate(targets), (X["TS"] < "D040").to_numpy()


def test_follow_through_known_answers():
    X, target, rows = ft_data()
    x, table = ft.follow_through(X, target, rows)
    t = table.set_index("ALLOCATION")
    for a in ("A0", "A1", "A2", "A3", "A4"):
        m = rows & (X["ALLOCATION"] == a).to_numpy()
        own = np.corrcoef(X["RET_1"].to_numpy()[m], target[m])[0, 1]
        g = rows & (X["GROUP"] == t.loc[a, "GROUP"]).to_numpy()
        grp = np.corrcoef(X["RET_1"].to_numpy()[g], target[g])[0, 1]
        assert t.loc[a, "n"] == 40 and np.isclose(t.loc[a, "own"], own) and np.isclose(t.loc[a, "group"], grp)
        assert np.isclose(t.loc[a, "value"], (40 * own + 600 * grp) / (40 + 600))
    assert t.loc["A5", "n"] == 0 and np.isclose(t.loc["A5", "value"], t.loc["A5", "group"])   # no window rows
    assert t.loc["A0", "own"] > 0.3 and t.loc["A1", "own"] < -0.3
    # the row value ranks the trait within the group on the same TS: A0 top, A1 bottom
    first = (X["TS"] == "D000").to_numpy()
    xa = dict(zip(X.loc[first, "ALLOCATION"], x[first]))
    assert np.isclose(xa["A0"], 5 / 6) and np.isclose(xa["A1"], 1 / 6) and np.isclose(xa["A2"], 0.5)
    assert np.isclose(xa["A3"] + xa["A4"], 1.0)


def test_follow_through_reads_only_the_window():
    X, target, rows = ft_data()
    x, table = ft.follow_through(X, target, rows)
    other = target.copy()
    other[~rows] = np.random.default_rng(9).normal(0, 50, (~rows).sum())     # the fold's targets change
    other_nan = np.where(rows, target, np.nan)                                  # or are not there at all
    for t2 in (other, other_nan):
        x2, table2 = ft.follow_through(X, t2, rows)
        assert np.allclose(x, x2, equal_nan=True)
        pd.testing.assert_frame_equal(table, table2)


def test_p5_votes_momentum_on_top_half_and_reversal_below():
    group = np.array([1, 1, 1, 2])
    cols = {"f09_k5": np.array([0.8, 0.8, 0.8, 0.3]), "f22": np.array([0.7, 0.3, np.nan, 0.9])}
    m = {"group": "all", "feature_col": "f09_k5", "cond": "f22", "half": "flip", "direction": MOM}
    x = bk.member_x(m, cols, group)
    assert np.allclose(x, [0.8, 0.2, np.nan, 0.3], equal_nan=True)
    assert sc.feature_calls(x, MOM).tolist() == [1, 0, 1, 0]
    m_cond = {**m, "half": "top", "group": "1"}                       # a conditioner pair in one group
    assert np.allclose(bk.member_x(m_cond, cols, group), [0.8, np.nan, np.nan, np.nan], equal_nan=True)


# ---------------------------------------------------------------- groups present in all three blocks

def test_eligible_groups():
    dev = long_dev(seed=4)
    lo, hi = 300, 899
    keep = ~((dev.group == 1) & (dev.X["time"].to_numpy() < 495))     # group 1 joins 5 days before block 1
    keep &= ~((dev.group == 2) & (dev.X["time"].to_numpy() < 400))    # group 2: half of block 0 exactly
    keep &= ~((dev.group == 3) & (dev.X["time"].to_numpy() < 401))    # group 3: one date short of half
    X = dev.X[keep].drop(columns=["date", "time", "fold"]).reset_index(drop=True)
    order = dev.dates[["TS", "time", "fold"]]
    d2 = sc.make_dev(X, dev.target[keep], order)
    assert wf.eligible_groups(sc.window(d2, lo, hi)) == [2, 4]


# ---------------------------------------------------------------- versions and the pick rule

def cand(name, kind, group, sharpe):
    return {"name": name, "kind": kind, "group": group, "rank_sharpe": sharpe}


def test_versions_and_eligibility():
    picks = pd.DataFrame([
        {"name": "f12", "group": "all", "joins_book": True, "direction": MOM, "k": pd.NA, "floor_sharpe": 3.0, "sharpe": 3.1},
        {"name": "f13z_k5", "group": 4, "joins_book": True, "direction": MOM, "k": 5, "floor_sharpe": 2.0, "sharpe": 2.2},
        {"name": "f07", "group": 1, "joins_book": True, "direction": MOM, "k": pd.NA, "floor_sharpe": 4.0, "sharpe": 4.0},
        {"name": "f09_k5", "group": "all", "joins_book": False, "direction": MOM, "k": 5, "floor_sharpe": 5.0, "sharpe": 5.0}])
    written = pd.DataFrame([{"pair": "P5", "group": "all", "kind": "written", "feature_col": "f09_k5", "direction": MOM,
                             "cond": "f22", "half": "flip", "sharpe": 2.5, "joins_book": True}])
    sweep = pd.DataFrame([{"pair": "f11_k20|f20|top", "group": "all", "kind": "sweep", "feature_col": "f11_k20",
                           "direction": MOM, "cond": "f20", "half": "top", "sharpe": 3.5, "joins_book": True},
                          {"pair": "f04z_k5|f06_k3|top", "group": 3, "kind": "sweep", "feature_col": "f04z_k5",
                           "direction": MOM, "cond": "f06_k3", "half": "top", "sharpe": 6.0, "joins_book": True}])
    c = bk.candidates(picks, written, sweep, eligible=[2, 3, 4])      # group 1 not present in all blocks
    names = [x["name"] for x in c]
    assert names == ["f04z_k5|f06_k3|top|3", "f11_k20|f20|top|all", "f12|all", "P5|all", "f13z_k5|4"]
    assert [x["name"] for x in bk.for_version(c, "V2")] == ["f11_k20|f20|top|all", "f12|all", "P5|all"]
    assert [x["name"] for x in bk.for_version(c, "V4")] == ["f12|all", "P5|all", "f13z_k5|4"]
    assert bk.for_version(c, "V3") == c


def rule_scores(v1, means):
    rows = [{"version": "V1", "group": "all", "fold": f, "mean": m, "t_vs_v1": np.nan} for f, m in enumerate(v1)]
    for v, (ms, t) in means.items():
        rows += [{"version": v, "group": "all", "fold": f, "mean": m, "t_vs_v1": np.nan} for f, m in enumerate(ms)]
        rows.append({"version": v, "group": "all", "fold": "all", "mean": np.mean(ms), "t_vs_v1": t})
    rows.append({"version": "V1", "group": "all", "fold": "all", "mean": np.mean(v1), "t_vs_v1": np.nan})
    return pd.DataFrame(rows)


def test_pick_rule():
    v1 = [0.02, 0.02, 0.02, 0.02]
    s = rule_scores(v1, {"V2": ([0.03, 0.03, 0.01, 0.01], 3.0),      # beats V1 in 2 folds: out
                         "V3": ([0.03, 0.03, 0.03, 0.01], 2.0),      # 3 folds: kept
                         "V4": ([0.03, 0.03, 0.03, 0.03], 1.5)})     # 4 folds: kept, lower t
    pick, table = wf.pick_rule(s, {"V2": 4, "V3": 9, "V4": 6})
    assert pick == "V3" and table.set_index("version")["kept"].tolist() == [False, True, True]
    s = rule_scores(v1, {"V2": ([0.02, 0.02, 0.03, 0.03], 2.0),      # equal to V1 does not beat it: 2 folds, out
                         "V3": ([0.03, 0.03, 0.03, 0.03], 2.0),
                         "V4": ([0.03, 0.03, 0.03, 0.03], 2.0)})
    assert wf.pick_rule(s, {"V2": 3, "V3": 9, "V4": 6})[0] == "V4"   # tie on t: fewer members
    assert wf.pick_rule(s, {"V2": 3, "V3": 6, "V4": 6})[0] == "V4"   # tie on members too: the simpler, V4
    s = rule_scores(v1, {v: ([0.01, 0.03, 0.01, 0.03], 1.0) for v in ("V2", "V3", "V4")})
    assert wf.pick_rule(s, {"V2": 1, "V3": 1, "V4": 1})[0] == "V1"   # none kept


def test_empty_book_calls_one():
    assert bk.book_calls([], 5).tolist() == [1, 1, 1, 1, 1]


# ---------------------------------------------------------------- the 8 Dec fixes

def test_fix1_follow_through_never_judged_on_its_own_targets():
    """Each block's 22 comes from the other blocks; the fold's from the whole window."""
    X, target, _ = ft_data()
    d = X["TS"].str[1:].astype(int).to_numpy()
    block = np.where(d < 36, d // 12, -1)                             # three blocks of 12 dates, then the fold
    inside = block >= 0
    x, tables = ft.follow_through_blocks(X, target, block)
    assert set(tables) == {"window", 0, 1, 2}
    for b in (0, 1, 2):
        m = block == b
        want, table = ft.follow_through(X, target, inside & ~m)
        assert np.allclose(x[m], want[m], equal_nan=True)
        pd.testing.assert_frame_equal(tables[b], table)
        other = target.copy()
        other[m] = np.random.default_rng(b).normal(0, 50, m.sum())   # block b's own targets change...
        x2, tables2 = ft.follow_through_blocks(X, other, block)
        assert np.allclose(x2[m], x[m], equal_nan=True)               # ...but not block b's 22
        pd.testing.assert_frame_equal(tables2[b], tables[b])
        for b2 in {0, 1, 2} - {b}:                                    # the blocks measured on b do move
            assert not np.allclose(tables2[b2]["value"], tables[b2]["value"])
    full, _ = ft.follow_through(X, target, inside)
    assert np.allclose(x[~inside], full[~inside], equal_nan=True)     # the fold: measured on the whole window
    fold_changed = np.where(inside, target, np.random.default_rng(7).normal(0, 50, len(target)))
    assert np.allclose(ft.follow_through_blocks(X, fold_changed, block)[0], x, equal_nan=True)


def test_fix2_silent_rows_call_sign_and_an_empty_book_is_v1():
    fallback = np.array([0, 1, 0, 1, 0], np.int8)
    m1 = {"x": np.array([0.9, np.nan, 0.5, np.nan, 0.2]), "direction": MOM}
    m2 = {"x": np.array([np.nan, np.nan, np.nan, 0.5, 0.3]), "direction": REV}
    # row 0: m1 votes up; row 1: nobody reads; rows 2-3: the only reading is exactly 0.5 (a vote of 0);
    # row 4: m1 votes -0.3, m2 (reversal) +0.2, so the sum is below 0
    assert bk.book_calls([m1, m2], 5, fallback).tolist() == [1, 1, 0, 1, 0]
    assert bk.book_calls([m1, m2], 5).tolist() == [1, 1, 1, 1, 0]     # without a fallback: the 7 Dec rule
    assert np.array_equal(bk.book_calls([], 5, fallback), fallback)    # no members: exactly the fallback


def test_fix2_book_pnl_and_joining_in_the_window_use_sign_on_silent_rows():
    dev = long_dev(seed=6)
    w = sc.window(dev, 300, 899)
    fallback = (np.random.default_rng(6).uniform(size=len(dev.y)) > 0.5).astype(np.int8)
    x = np.where(dev.group <= 2, np.random.default_rng(7).uniform(size=len(dev.y)), np.nan)   # silent on groups 3-4
    c = {"name": "c", "kind": "solo", "group": "all", "x": x, "direction": MOM, "rank_sharpe": 1.0}
    members, steps = bk.build(w, [c], fallback=fallback)
    want = sc.daily(w, np.where(dev.group <= 2, sc.feature_calls(x, MOM), fallback))["pnl"].to_numpy()
    assert np.allclose(bk.book_daily(w, members, fallback)[1].to_numpy(), want)
    assert np.isclose(steps["book_sharpe_after"].iloc[0], sc.stats(want)["sharpe"])


def test_fix3_a_book_that_fails_its_window_gates_gives_way_to_v1():
    dev = long_dev(seed=8, per_cell=4)
    w = sc.window(dev, 300, 899)
    fallback = wf.sign_calls(dev)
    good = reading(dev, 0.65, 8)                                      # right 65% of the time, half 1 calls
    long_only = np.where(np.random.default_rng(9).uniform(size=len(dev.y)) < 0.8, 0.9, 0.1)   # 80% 1 calls
    for x, ok in ((good, True), (long_only, False)):
        c = {"name": "c", "kind": "solo", "group": "all", "x": x, "direction": MOM, "rank_sharpe": 1.0}
        members, steps, chk, used = wf.window_book(w, [c], [0.01, 0.02], fallback, draws=200)
        assert len(members) == 1 and chk["gates_total"] == 8
        assert (len(used) == 1) == ok, chk
        assert chk["gate_balance"] == ok
    members, steps, chk, used = wf.window_book(w, [], [0.01], fallback, draws=200)
    assert members == [] and used == []                               # nothing passed: the fold uses V1


# ---------------------------------------------------------------- steps 2-4 run end to end on a window

def test_steps_2_to_4_on_a_small_window():
    """Wiring check: solo, pairs and the book run on a made-up window and only read its rows."""
    X = synth_rows(n_dates=60, per_group=4, seed=13)
    rng = np.random.default_rng(13)
    target = rng.normal(0, 0.01, len(X)) + 0.3 * X["RET_1"].to_numpy()
    order = pd.DataFrame({"TS": [f"D{d:04d}" for d in range(60)], "time": np.arange(60),
                          "fold": np.where(np.arange(60) >= 50, 0, -1)})
    dev = sc.make_dev(X, target, order)
    F, cat = ft.compute(dev.X)
    w = sc.window(dev, 0, 44)
    x22, _ = ft.follow_through(dev.X, dev.target, w.in_folds)
    cols = {c: F[c].to_numpy() for c in F.columns}
    cols["f22"] = x22
    lines, daily = [], {}
    for g in ("all", 1):
        ln, dl = solo.solo_tries(w, cols, cat, g, draws=100)
        lines += ln
        daily.update(dl)
    summary, picks = solo.finish(lines, daily)
    assert len(summary) == 57 * 2 * 2 and summary["gates_total"].eq(8).all()
    assert {"block0_mean", "block2_mean", "balance"} <= set(summary.columns)
    assert {"idea_passed", "joins_book"} <= set(picks.columns)
    pw = pr.Window(w, cols, picks, cat.loc[cat["role"] == "vote", "family"].unique())
    wl, sl, pdaily, fw, fs = [], [], {}, {}, {}
    for g in ("all", 1):
        a, b, c = pr.written(pw, g)
        wl += a
        pdaily.update(b)
        fw.update({(g, k): v for k, v in c.items()})
        a, b, c = pr.sweep(pw, g, "f22")
        sl += a
        pdaily.update(b)
        fs.update({(g, k): v for k, v in c.items()})
    written, sweep = pr.finish(wl, sl, pdaily, fw, fs)
    assert written["pair"].tolist() == ["P1", "P2", "P3", "P4", "P5"] * 2
    assert written.set_index("pair").loc["P5", "cond"].eq("f22").all() and len(sweep) == 20 * 2 * 2
    picks.loc[picks["name"] == "f12", "joins_book"] = True                # make sure the book has a member
    cands = bk.with_x(bk.candidates(picks, written, sweep, eligible=[1]), cols, dev.group)
    members, steps = bk.build(w, bk.for_version(cands, "V3"))
    assert len(members) >= 1 and steps["joined"].iloc[0]
    calls = bk.book_calls(members, len(dev.y))
    assert set(np.unique(calls)) <= {0, 1}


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
