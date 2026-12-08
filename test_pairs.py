"""Checks for the machinery of pairs.py on made-up data with known answers. Run: python test_pairs.py"""
import numpy as np
import pandas as pd

import pairs as pr
import scoring as sc


def synth(n_dates=120, groups=(1, 2, 3, 4), per_group=10, seed=0):
    """Made-up dev data: every allocation on every date, times 0..n_dates-1, four equal folds."""
    rng = np.random.default_rng(seed)
    alloc = np.arange(len(groups) * per_group)
    X = pd.DataFrame({"TS": np.repeat([f"D{t:04d}" for t in range(n_dates)], len(alloc)),
                      "ALLOCATION": np.tile([f"A{a:03d}" for a in alloc], n_dates),
                      "GROUP": np.tile(np.repeat(groups, per_group), n_dates)})
    order = pd.DataFrame({"TS": [f"D{t:04d}" for t in range(n_dates)], "time": np.arange(n_dates),
                          "fold": np.arange(n_dates) * 4 // n_dates})
    return sc.make_dev(X, rng.normal(size=len(X)), order)


def test_slides_keep_20_days():
    fo = pr.Folds(synth())
    assert fo.slides == list(range(20, 101))                      # 120 dates round a circle: 20..100


def test_fakes_slide_same_allocation_far_away():
    dev = synth(seed=1)
    fo = pr.Folds(dev)
    code = fo.a * 1000 + fo.p                                       # which allocation and date a value came from
    for fake in fo.fakes(code.astype(float), swap=False, seed=1)[:20]:
        src_a, src_p = fake // 1000, fake % 1000
        assert np.array_equal(src_a, fo.a)
        gap = np.abs(src_p - fo.p)
        assert np.minimum(gap, fo.D - gap).min() >= 20


def test_turnover_swap_stays_in_group():
    dev = synth(seed=2)
    fo = pr.Folds(dev)
    for fake in fo.fakes(fo.a.astype(float), swap=True, seed=2)[:20]:
        src = fake.astype(int)
        assert np.array_equal(fo.alloc_group[src], fo.group)       # same group
        per_date = pd.Series(src).groupby(fo.p).nunique()
        assert (per_date == fo.na).all()                            # a permutation on every date
        assert (src != fo.a).mean() > 0.5                           # most allocations moved


def test_quick_sharpe_matches_scoring():
    dev = synth(seed=3)
    fo = pr.Folds(dev)
    rng = np.random.default_rng(3)
    calls = (rng.uniform(size=len(dev.y)) > 0.5).astype(np.int8)
    active = rng.uniform(size=len(fo.rows)) > 0.4
    mask = np.zeros(len(dev.y), bool)
    mask[fo.rows[active]] = True
    want = sc.evaluate(dev, calls=calls, mask=mask, draws=200)["summary"]["sharpe"]
    assert np.isclose(fo.sharpe(calls[fo.rows], active), want)


def test_halves_and_flip():
    v = np.array([0.2, 0.5, 0.8, np.nan])
    assert pr.in_half(v, "top").tolist() == [False, False, True, False]
    assert pr.in_half(v, "bottom").tolist() == [True, False, False, False]
    x = np.array([0.8, 0.8, 0.8, 0.8])
    assert np.allclose(pr.flipped(x, np.array([0.9, 0.1, 0.5, np.nan])), [0.8, 0.2, 0.5, np.nan], equal_nan=True)


def test_best_fake_p():
    rng = np.random.default_rng(4)
    fakes = rng.normal(0, 1, (3, 100))
    p, best = pr.best_fake_p(np.array([10.0, 0.0, np.nan]), fakes, ["a", "b", "c"], seed=4)
    assert p[0] == 1 / (1 + pr.N_DRAWS) and p[1] > 0.5 and p[2] == 1.0
    assert best.min() >= np.max(fakes.min(axis=1))                  # the best of three is never below each try's worst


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
