"""Checks for scoring.py on made-up data with known answers. Run: python test_scoring.py"""
import os
import tempfile

import numpy as np
import pandas as pd

import scoring as sc

MOM, REV = sc.MOMENTUM, sc.REVERSAL


def synth(n_dates=120, groups=(1, 2, 3, 4), per_cell=20, seed=0):
    """Made-up dev data: dates at times 0..n_dates-1, all in four equal folds, normal targets."""
    rng = np.random.default_rng(seed)
    ts = np.repeat(np.arange(n_dates), len(groups) * per_cell)
    X = pd.DataFrame({"TS": [f"D{t:04d}" for t in ts],
                      "GROUP": np.tile(np.repeat(groups, per_cell), n_dates)})
    order = pd.DataFrame({"TS": [f"D{t:04d}" for t in range(n_dates)], "time": np.arange(n_dates),
                          "fold": np.arange(n_dates) * 4 // n_dates})
    return sc.make_dev(X, rng.normal(size=len(X)), order)


def aligned(dev, share, seed):
    """A 0/1 reading that matches the label on about `share` of the rows."""
    flip = np.random.default_rng(seed).uniform(size=len(dev.y)) > share
    return np.where(flip, 1 - dev.y, dev.y).astype(float)


def test_pnl_basics():
    dev = synth()
    assert np.allclose(sc.daily(dev, dev.y)["pnl"], 1)
    assert np.allclose(sc.daily(dev, 1 - dev.y)["pnl"], -1)
    ones = sc.daily(dev, np.ones_like(dev.y))
    assert np.allclose(ones["pnl"], ones["always1"])
    assert np.isclose(ones["pnl"].iloc[0], 2 * (dev.y[dev.date == 0].mean() - 0.5))


def test_calls_and_ties():
    x = np.array([0.2, 0.5, np.nan, 0.8])
    assert sc.feature_calls(x, MOM).tolist() == [0, 1, 1, 1]
    assert sc.feature_calls(x, REV).tolist() == [1, 1, 1, 0]
    # opposite votes cancel to 0, and 0 calls 1
    assert sc.book_calls([sc.vote(x, MOM), sc.vote(1 - x, MOM)]).tolist() == [1, 1, 1, 1]


def test_reversal_mirrors_momentum():
    dev = synth(seed=1)
    x = np.random.default_rng(1).uniform(size=len(dev.y))
    mom = sc.daily(dev, sc.feature_calls(x, MOM))["pnl"]
    rev = sc.daily(dev, sc.feature_calls(x, REV))["pnl"]
    assert np.allclose(mom, -rev)


def test_fold_table_always_1():
    dev = synth(seed=2)
    t = sc.fold_table(dev, np.ones_like(dev.y)).set_index("fold")
    assert np.allclose(t["corr_always1"], 1)
    assert np.allclose(t["mean"], t["always1_mean"])
    assert t["acc_0"].isna().all() and np.allclose(t["share_1"], 1)
    assert t.loc["all", "dates"] == 120 and t.loc[0, "dates"] == 30
    assert np.isclose(t.loc["all", "accuracy"], dev.y.mean())


def test_shuffle_null_matches_real_shuffling():
    dev = synth(n_dates=40, per_cell=10, seed=3)
    calls = (np.random.default_rng(3).uniform(size=len(dev.y)) > 0.5).astype(np.int8)
    fast = sc.null_shuffle(dev, calls, draws=4000, seed=4)["null"]
    cell = dev.date * 16 + dev.group
    base = np.argsort(cell, kind="stable")
    rng, slow = np.random.default_rng(5), []
    for _ in range(4000):
        y = np.empty_like(dev.y)
        y[base] = dev.y[np.lexsort((rng.random(len(cell)), cell))]     # targets shuffled within cells
        n = np.bincount(dev.date)
        slow.append(np.mean(2 * (np.bincount(dev.date, weights=calls == y) / n - 0.5)))
    slow = np.array(slow)
    se = np.sqrt(fast.var() / len(fast) + slow.var() / len(slow))
    assert abs(fast.mean() - slow.mean()) < 4 * se
    assert 0.9 < fast.std() / slow.std() < 1.1


def test_shuffle_null_finds_signal_and_not_noise():
    dev = synth(seed=6)
    signal = sc.null_shuffle(dev, sc.feature_calls(aligned(dev, 0.6, 6), MOM), draws=2000)
    noise = sc.null_shuffle(dev, sc.feature_calls(np.random.default_rng(7).uniform(size=len(dev.y)), MOM),
                            draws=2000)
    assert signal["p"] < 0.001 and noise["p"] > 0.05


def test_slide_null():
    dev = synth(n_dates=200, seed=8)
    cell = dev.date * 16 + dev.group
    majority_up = pd.Series(dev.y).groupby(cell).transform("mean").to_numpy() > 0.5
    x = majority_up.astype(float)                                       # a perfect date-level reading
    assert sc.is_date_level(dev, x) and not sc.is_date_level(dev, aligned(dev, 0.6, 8))
    r = sc.null_slide(dev, x, MOM)
    assert r["p"] < 0.01
    assert r["shifts"].tolist() == list(range(20, 181))                # every slide of 20+ days, both ways
    rng = np.random.default_rng(9)
    noise = rng.uniform(size=200)[dev.date]                             # one random value per TS
    assert sc.is_date_level(dev, noise) and sc.null_slide(dev, noise, MOM)["p"] > 0.05


def test_floor_pick():
    pick, floors = sc.floor_pick({3: 1.0, 5: 0.2, 10: 0.8, 20: 0.7})
    assert pick == 20 and floors == {3: 0.2, 5: 0.2, 10: 0.2, 20: 0.7}


def test_halves():
    fold = np.repeat([0, 1, 2, 3], 50)
    up = np.tile([0.1, 0.3], 100)
    assert sc.halves(pd.DataFrame({"fold": fold, "pnl": up}))["gate_halves"]
    weak = np.where(fold < 2, up, np.tile([-0.5, 0.6], 100))           # Sharpe far below half
    assert not sc.halves(pd.DataFrame({"fold": fold, "pnl": weak}))["gate_halves"]
    neg = np.where(fold < 2, up, -up)
    assert not sc.halves(pd.DataFrame({"fold": fold, "pnl": neg}))["gate_halves"]


def test_deflated_sharpe():
    rng = np.random.default_rng(10)
    p = rng.normal(0.08, 1, 800)
    one, sr0 = sc.deflated_sharpe(p, [sc.sharpe_per_date(p)])
    sr = sc.sharpe_per_date(p)
    psr = sc.st.norm.cdf(sr * np.sqrt(799) / np.sqrt(1 - sc.st.skew(p) * sr
                                                    + (sc.st.kurtosis(p, fisher=False) - 1) / 4 * sr ** 2))
    assert sr0 == 0 and np.isclose(one, psr)
    tries = [sc.sharpe_per_date(rng.normal(0, 1, 800)) for _ in range(100)] + [sr]
    many, sr0_many = sc.deflated_sharpe(p, tries)
    assert sr0_many > 0 and many < one


def test_pbo():
    # On pure noise one dataset's PBO swings widely (its splits overlap), but it averages about 0.5.
    noise = [np.random.default_rng(s).normal(0, 1, (800, 40)) for s in range(20, 30)]
    assert 0.35 < np.mean([sc.pbo(n) for n in noise]) < 0.65
    skill = noise[0].copy()
    skill[:, 0] += 0.3
    assert sc.pbo(skill) < 0.05


def test_break_it():
    dev = synth(seed=12)
    rng = np.random.default_rng(12)
    members = {"strong": (aligned(dev, 0.6, 12), MOM),
               "noise_a": (rng.uniform(size=len(dev.y)), MOM),
               "noise_b": (rng.uniform(size=len(dev.y)), REV)}
    res = sc.break_it(dev, members, draws=500)
    assert res["removed"] == "strong" and res["members_left"] == 2


def test_load_dev_never_parses_sealed():
    """Sealed and embargo lines hold text where numbers belong; reading them would break the dtypes."""
    with tempfile.TemporaryDirectory() as tmp:
        pd.DataFrame({"TS": ["A", "B", "C", "D"], "time": [0, 30, 60, 90], "run": 0, "pos_in_run": 0,
                      "allocations": 2, "groups": 1, "block": ["dev", "dev", "embargo", "sealed"],
                      "fold": [-1, 0, -1, -1]}).to_csv(os.path.join(tmp, "qrt_date_order.csv"), index=False)
        ts = ["A", "B", "C", "D", "A", "B", "C", "D"]
        closed = [t in ("C", "D") for t in ts]
        with open(os.path.join(tmp, "X_train_t.csv"), "w") as f:
            f.write("ROW_ID,TS,ALLOCATION,RET_1,GROUP\n")
            for i, t in enumerate(ts):
                f.write(f"{i},{t},AL{i % 2},{'SEALED' if closed[i] else 0.01 * (i + 1)},1\n")
        with open(os.path.join(tmp, "y_train_t.csv"), "w") as f:
            f.write("ROW_ID,target\n")
            for i, t in enumerate(ts):
                f.write(f"{i},{'SEALED' if closed[i] else 0.001 * (i - 3)}\n")
        dev = sc.load_dev(tmp)
    assert sorted(dev.X["TS"].unique()) == ["A", "B"] and len(dev.X) == 4
    assert dev.X["RET_1"].dtype == float and dev.target.dtype == float
    assert dev.X["ROW_ID"].tolist() == [0, 1, 4, 5] and dev.y.tolist() == [0, 0, 1, 1]
    assert dev.in_folds.tolist() == [False, True, False, True]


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
