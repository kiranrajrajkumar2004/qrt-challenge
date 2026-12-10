"""Checks for screen.py on made-up data with known answers. Run: python test_screen.py"""
import numpy as np
import pandas as pd

import screen as scr


def test_buckets_equal_count_and_ties():
    v = np.arange(100, dtype=float)
    b = scr.bucket_of(v, np.sort(v))
    assert np.array_equal(np.bincount(b), [10] * 10)
    t = np.array([0.0] * 30 + list(np.arange(1, 71, dtype=float)))       # 30 equal values share one bucket
    bt = scr.bucket_of(t, np.sort(t))
    assert len(set(bt[:30])) == 1 and bt[0] == 1                           # mid-rank 0.15 -> bucket 1
    assert scr.bucket_of(np.array([np.nan]), np.sort(v))[0] == -1


def test_block_perms_keep_units_and_blocks():
    rng = np.random.default_rng(1)
    unit = np.repeat([0, 1, 2], 120)
    slot = np.tile(np.arange(120), 3)
    p = scr.block_perms(unit, slot, 5, rng)
    for c in range(5):
        assert np.array_equal(unit[p[c]], unit)                            # values stay with their unit
        for u in range(3):
            src_slots = slot[p[c]][unit == u]
            assert sorted(src_slots) == list(range(120))                   # every slot used once
            runs = src_slots.reshape(4, 30)                                 # each block arrives whole, in order
            assert all(np.array_equal(r, np.arange(r[0], r[0] + 30)) for r in runs)
    assert not np.array_equal(p[0], p[1])


def synth(n_alloc=40, n_slots=900, seed=2):
    rng = np.random.default_rng(seed)
    alloc = np.repeat(np.arange(n_alloc), n_slots)
    slot = np.tile(np.arange(n_slots), n_alloc)
    group = alloc % 4 + 1
    X = pd.DataFrame({"time": slot, "ALLOCATION": [f"A{a}" for a in alloc]})
    date = slot.copy()
    return rng, X, date, group, slot


def screen_one(v, y, X, date, group, slot, level="row", copies=None):
    members = {"all": np.ones(len(v), dtype=bool), **{g: group == g for g in scr.GROUPS}}
    thirds = np.minimum(slot // 300, 2)
    tt = np.random.default_rng(3).integers(0, 3, len(v))
    copies = copies or scr.Copies(X, date, group, n_copies=100, seed=4)
    return pd.DataFrame(scr.screen_series("s", v, level, y, members, thirds, group, tt, copies)).set_index("group_set")


def test_planted_signal_passes():
    rng, X, date, group, slot = synth()
    v = rng.uniform(size=len(slot))
    y = (rng.uniform(size=len(slot)) < 0.5 + 0.2 * (v - 0.5)).astype(float)
    res = screen_one(v, y, X, date, group, slot)
    assert res["passes"].all(), res[["edge", "copies_beaten", "thirds_ok", "cross_ok"]]
    assert (res["direction"] == "momentum").all() and np.isclose(res.loc["all", "edge"], 0.18, atol=0.03)


def test_noise_rarely_passes_and_the_copies_are_fair():
    """20 features with no link to the outcome: at most 2 pass shared, and they beat about half the copies."""
    rng, X, date, group, slot = synth(seed=6)
    y = (rng.uniform(size=len(slot)) < 0.5).astype(float)
    copies = scr.Copies(X, date, group, n_copies=100, seed=7)
    res = [screen_one(rng.uniform(size=len(slot)), y, X, date, group, slot, copies=copies).loc["all"]
           for _ in range(20)]
    beaten = np.array([r["copies_beaten"] for r in res])
    assert sum(bool(r["passes"]) for r in res) <= 2, beaten
    assert 30 <= beaten.mean() <= 70, beaten


def test_reversal_is_found_too():
    rng, X, date, group, slot = synth(seed=5)
    v = rng.uniform(size=len(slot))
    y = (rng.uniform(size=len(slot)) < 0.5 - 0.2 * (v - 0.5)).astype(float)
    res = screen_one(v, y, X, date, group, slot)
    assert res.loc["all", "passes"] and res.loc["all", "direction"] == "reversal"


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
