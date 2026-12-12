"""Checks for agreement.py on made-up data with known answers. Run: python test_agreement.py"""
import numpy as np
import pandas as pd

import agreement as ag


def test_calls_follow_the_cell():
    x = np.array([0.5, 0.56, 0.44, 0.55, 0.9, np.nan, 0.1])
    assert ag.calls_at(x, 0.05, 1).tolist() == [0, 1, -1, 0, 1, 0, -1]      # |d| = 0.05 exactly is silent
    assert ag.calls_at(x, 0.05, -1).tolist() == [0, -1, 1, 0, -1, 0, 1]     # reversal flips the call
    assert ag.calls_at(x, 0.0, 1).tolist() == [0, 1, -1, 1, 1, 0, -1]


def test_agreement_counts_only_rows_both_vote_on():
    C = np.array([[1, 1, -1, 0, 1, 0],
                  [1, -1, -1, 1, 0, 0],
                  [0, 0, 0, 0, 0, 1]], dtype=np.int8)
    A, both = ag.agreement(C)
    assert both[0, 1] == 3 and np.isclose(A[0, 1], 2 / 3)                  # rows 0-2: same, differ, same
    assert both[0, 2] == 0 and A[0, 2] == 0.0                               # no shared row: 0%
    assert np.allclose(np.diag(A)[:2], 1.0) and both[0, 0] == 4
    assert np.allclose(A, A.T)


def test_join_skips_near_copies_in_rank_order():
    A = np.array([[1.0, 0.95, 0.6, 0.92],
                  [0.95, 1.0, 0.6, 0.5],
                  [0.6, 0.6, 1.0, 0.7],
                  [0.92, 0.5, 0.7, 1.0]])
    assert ag.join(4, A, 0.90) == [0, 2]                                    # 1 and 3 repeat 0
    assert ag.join(4, A, 0.93) == [0, 2, 3]                                 # 3 agrees 92% with 0: joins at 93%
    assert ag.join(4, A, 0.93, k=2) == [0, 2]
    assert ag.join(4, A, 1.0) == [0, 1, 2, 3]


def test_rank_order_ties():
    d = pd.DataFrame(dict(series=["b", "a", "c", "d", "e"], share_15=[1.0, 1.0, 1.0, 0.5, 0.0],
                          floor_15=[2.0, 2.0, 3.0, 9.0, 9.0], sharpe_15=[4.0, 4.0, 1.0, 9.0, 9.0]))
    assert ag.rank_order(d, "15")["series"].tolist() == ["c", "a", "b", "d"]   # share, floor, Sharpe, id; no share 0


def test_ret1_calls_match_the_baseline():
    assert ag.ret1_calls([0.02, -0.01, 0.0, np.nan]).tolist() == [1, -1, 1, 1]   # 0 or missing calls up


def test_against_share_counts_the_equal_vote():
    C = np.array([[1, 1, -1, 0, 0],
                  [1, -1, -1, 0, 1],
                  [-1, -1, -1, 0, 1]], dtype=np.int8)
    b = np.array([1, 1, 1, 1, -1], dtype=np.int8)
    # members 0 and 1: sums 2, 0, -2, 0, 1 -> calls 1, none, -1, none, 1: against b on rows 2 and 4
    assert np.isclose(ag.against_share(C, [0, 1], b), 2 / 5)
    # all three: sums 1, -1, -3, 0, 2 -> against on rows 1, 2 and 4
    assert np.isclose(ag.against_share(C, [0, 1, 2], b), 3 / 5)
    assert ag.against_share(C, [], b) == 0.0


def test_feature_families_read_the_feature_not_the_partner():
    import grid
    defs = {"f13z_k5|f14_top": grid.GridSeries("f13z_k5|f14_top", "sweep", ("all",), (3, 5), ("f13z_k5",) * 2,
                                               ("f14_k3", "f14_k5"), "top"),
            "f23": grid.GridSeries("f23", "single", ("all",), (5, 10), ("f23_k5", "f23_k10"), (None, None))}
    fams = ag.feature_families(defs)
    assert fams == {"f13z_k5|f14_top": frozenset({"f13z"}), "f23": frozenset({"f23"})}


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
