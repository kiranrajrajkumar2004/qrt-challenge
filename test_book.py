"""Checks for the joining rule in book.py on made-up data with known answers. Run: python test_book.py"""
import numpy as np

import book as bk
import scoring as sc
from test_pairs import synth


def reading(dev, share, seed):
    """A 0-1 reading that sits on the label's side of 0.5 on about `share` of the rows."""
    rng = np.random.default_rng(seed)
    right = rng.uniform(size=len(dev.y)) < share
    side = np.where(right, dev.y, 1 - dev.y)
    return np.where(side == 1, 0.5 + rng.uniform(0.05, 0.5, len(dev.y)), 0.5 - rng.uniform(0.05, 0.5, len(dev.y)))


def cand(name, x, sharpe):
    return {"name": name, "kind": "solo", "group": "all", "x": x, "direction": sc.MOMENTUM, "rank_sharpe": sharpe}


def test_joining_rule():
    dev = synth(n_dates=200, per_group=25, seed=21)
    g12 = np.isin(dev.group, [1, 2])
    strong = np.where(g12, reading(dev, 0.62, 1), reading(dev, 0.5, 5))     # right on groups 1-2, a coin flip on 3-4
    near_copy = np.clip(strong + np.random.default_rng(2).normal(0, 0.01, len(strong)), 0, 1)
    other = np.where(g12, np.nan, reading(dev, 0.62, 3))      # right on groups 3-4 only, silent elsewhere
    noise = np.random.default_rng(4).uniform(size=len(strong))
    cands = [cand("strong", strong, 9.0), cand("near_copy", near_copy, 8.9),
             cand("noise", noise, 8.0), cand("other", other, 7.0)]
    members, steps = bk.build(dev, cands)
    why = dict(zip(steps["name"], steps["why"]))
    assert members[0]["name"] == "strong"
    assert why["near_copy"] == "correlated with the book"
    assert why["noise"] == "does not raise the book's Sharpe"
    assert why["other"] == "joined" and [m["name"] for m in members] == ["strong", "other"]
    after = steps.set_index("name")["book_sharpe_after"]
    assert after["other"] > after["strong"]


def test_silent_rows_vote_nothing():
    dev = synth(n_dates=40, per_group=5, seed=22)
    x = np.where(dev.group == 1, 0.9, np.nan)                  # votes up on group 1 only
    calls, _ = bk.book_daily(dev, [cand("g1", x, 1.0), cand("g1_down", np.where(dev.group == 1, 0.2, np.nan), 0.5)])
    assert (calls[dev.group == 1] == 1).all()                  # 0.4 up beats 0.3 down
    assert (calls[dev.group != 1] == 1).all()                  # nobody votes: the sum is 0, which calls 1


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
