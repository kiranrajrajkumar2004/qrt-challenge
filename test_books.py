"""Checks for books.py on made-up data with known answers. Run: python test_books.py"""
import numpy as np
import pandas as pd

import books as bk
import grid

CALLS = np.array([[1, 1, 0, -1],
                  [-1, 1, 1, 0],
                  [1, 0, -1, 0]], dtype=np.int8)
FLOORS = np.array([3.0, 2.0, 1.0])


def test_book_vote_three_ways():
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "equal"), [1 / 3, 2 / 3, 0, -1 / 3])
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "weighted"), [2 / 6, 5 / 6, 1 / 6, -3 / 6])
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "ranked"), [1, 1, 1, -1])     # highest floor that votes decides


def test_book_vote_with_stops_keeps_the_scale():
    f = np.array([[0.5] * 4, [1.0] * 4, [1.0, 1.0, 0.0, 1.0]])                  # 0 halved; 2 out on row 2
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "equal", f), [0.5 / 3, 1.5 / 3, 1 / 3, -0.5 / 3])
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "weighted", f), [0.5 / 6, 3.5 / 6, 2 / 6, -1.5 / 6])
    # ranked: 0 sorts by 1.5 (halved), below 1's 2.0; row 3: only 0 votes, at half
    assert np.allclose(bk.book_vote(CALLS, FLOORS, "ranked", f), [-1, 1, 1, -0.5])


def test_ranked_ties_go_to_the_earlier_member():
    assert bk.book_vote(np.array([[1], [-1]], dtype=np.int8), np.array([2.0, 2.0]), "ranked").tolist() == [1.0]


def test_stop_slots_from_the_running_high():
    p = np.array([0.25, 0.25, -0.5, -0.375, 0.125, -0.75])        # cum .25 .5 0 -.375 -.25 -1; below high 0 0 .5 .875
    assert bk.stop_slots(p, 0.25, 100) == (102.0, 103.0)          # 1.5 swings = .375 at slot 102; 2.5 = .625 at 103
    assert bk.stop_slots(np.array([-0.5, 0.25]), 0.25, 100) == (100.0, np.inf)   # the start counts as a high
    assert bk.stop_slots(np.array([0.1, 0.1]), 0.25, 100) == (np.inf, np.inf)


def test_stop_factors_start_after_the_slot():
    f = bk.stop_factors(np.array([100, 102, 103, 104]), np.array([102.0]), np.array([103.0]))
    assert f.tolist() == [[1.0, 1.0, 0.5, 0.0]]


def test_own_pnl_adds_dates_that_share_a_slot():
    calls = np.array([[1, 1, -1, 1]], dtype=np.int8)
    bet = np.array([1.0, -1.0, -1.0, 1.0])
    p = bk.own_pnl_slots(calls, bet, np.array([0, 0, 1, 2]), np.array([2.0, 1.0, 1.0]), np.array([0, 0, 1]))
    assert np.allclose(p, [[0.0 + 1.0, 1.0]])                     # dates 0 and 1 share slot 0


def test_join_compares_counts_exactly():
    c = [np.array([1] * 10 + [0, 0], dtype=np.int8),             # member
         np.array([1] * 10 + [0, 0], dtype=np.int8),             # the same calls: skipped
         np.array([1] * 9 + [-1, 0, 0], dtype=np.int8),          # agrees on 9 of 10 = 90%: joins (not more than 90)
         np.array([0] * 10 + [1, -1], dtype=np.int8)]            # no shared row: joins
    assert bk.join(lambda i: c[i], 4, 90) == [0, 2, 3]
    assert bk.join(lambda i: c[i], 4, 89) == [0, 3]


def test_calls_from_total_ties_give_the_fallback():
    total = np.array([0.5, -0.2, 0.0, 1e-12, -1e-12, 2e-9])
    fb = np.array([-1, 1, -1, 1, -1, -1], dtype=np.int8)
    assert bk.calls_from_total(total, fb).tolist() == [1, -1, -1, 1, -1, 1]


def test_setting_calls_copy_flips_the_feature_and_keeps_the_partner():
    cols = {"fx": np.array([0.9, 0.1, 0.7, 0.8]), "p": np.array([0.9, 0.9, 0.9, 0.1])}
    line = {"series": "s", "feature_col_15": "fx", "partner_col_15": np.nan, "t_15": 0.1, "direction_15": "momentum"}
    rows = np.arange(4)
    assert bk.setting_calls(cols, {}, line, "15", rows).tolist() == [1, -1, 1, 1]
    signs = {"row": np.array([[-1, 1, -1, 1]], dtype=np.int8)}
    assert bk.setting_calls(cols, {}, line, "15", rows, signs, {"fx": "row"}, 0).tolist() == [-1, -1, -1, 1]
    defs = {"s": grid.GridSeries("s", "sweep", ("all",), (None,), ("fx",), ("p",), "top")}
    line_p = dict(line, partner_col_15="p")
    assert bk.setting_calls(cols, defs, line_p, "15", rows).tolist() == [1, -1, 1, 0]    # silent where p < 0.5
    rev = dict(line, direction_15="reversal")
    assert bk.setting_calls(cols, {}, rev, "15", rows).tolist() == [-1, 1, -1, -1]


def tiny_world(seed=3, n_alloc=4, n_slots=60, decisions=(20, 30, 40), window=20):
    rng = np.random.default_rng(seed)
    slot = np.repeat(np.arange(n_slots), n_alloc)
    alloc = np.tile(np.arange(n_alloc), n_slots)
    group = np.full(len(slot), 3)
    y = (rng.random(len(slot)) < 0.5).astype(np.int8)
    ret1 = rng.normal(size=len(slot))
    fr = grid.Frame(slot, group, y, np.arange(n_slots), decisions=np.array(decisions), window=window)
    return rng, slot, alloc, group, y, ret1, fr


def test_fallback_choice_picks_the_best_of_three():
    rng, slot, alloc, group, y, ret1, fr = tiny_world(n_slots=40, decisions=(20, 30))
    y = (rng.random(len(slot)) < 0.75).astype(np.int8)                      # mostly up: always 1 wins
    late = slot >= 20
    y[late] = (ret1[late] < 0).astype(np.int8)                               # later, every move reverts
    fr = grid.Frame(slot, group, y, np.arange(40), decisions=np.array([20, 30]), window=20)
    calls3 = (np.where(ret1 < 0, -1, 1).astype(np.int8), np.ones(len(slot), dtype=np.int8), bk.reverse_calls(ret1))
    ch = bk.fallback_choices(fr, slot, group, fr.bet, calls3)
    assert ch[:, 2].tolist() == [1, 2]                                       # group 3: always 1, then the reverse
    assert ch[:, [0, 1, 3]].sum() == 0                                       # no rows: sign(RET_1)
    tie = (np.ones(len(slot), dtype=np.int8),) * 2 + (calls3[2],)            # sign(RET_1) = always 1 here: a tie
    fr2 = grid.Frame(slot, group, (rng.random(len(slot)) < 0.75).astype(np.int8), np.arange(40),
                     decisions=np.array([20]), window=20)
    assert bk.fallback_choices(fr2, slot, group, fr2.bet, tie)[0, 2] == 0


def test_fallback_calls_hold_until_the_next_decision():
    choice = np.array([[0, 1, 2, 0], [2, 0, 0, 0]], dtype=np.int8)
    calls3 = (np.array([5, 5, 5, 5, 5]), np.array([6, 6, 6, 6, 6]), np.array([7, 7, 7, 7, 7]))
    out = bk.fallback_calls(choice, [10, 20], np.array([5, 10, 15, 20, 25]), np.array([1, 2, 3, 1, 1]), calls3)
    assert out.tolist() == [5, 6, 7, 7, 7]


def test_luck_rules_and_zero_series():
    assert bk.sharpe_t(np.zeros(5)) == (0.0, 0.0)
    cs = np.array([0.5] * 9 + [2.0])
    ps = np.array([0.1] * 95 + [1.5] * 5)
    assert bk.luck_rules(1.0, 2.5, cs, ps) == dict(none=True, luck=True, t=True, placebo=True)
    assert bk.luck_rules(1.0, 1.9, np.array([0.5] * 8 + [2.0] * 2), np.array([0.1] * 94 + [1.5] * 6)) == dict(
        none=True, luck=False, t=False, placebo=False)
    assert not bk.luck_rules(0.0, 0.0, cs, ps)["none"]


def test_placebo_signs_are_one_per_block():
    s = bk.placebo_signs(np.array([0, 0, 1, 1, 1, 2]), 50, 1)
    assert s.shape == (50, 6)
    assert np.all(s[:, 0] == s[:, 1]) and np.all(s[:, 2] == s[:, 4])
    assert set(np.unique(s)) <= {-1.0, 1.0}


def test_a_perfect_member_calls_the_truth_where_it_votes():
    rng, slot, alloc, group, y, ret1, fr = tiny_world()
    fx = np.where(alloc < 2, 0.5 + 0.4 * (2 * y - 1), 0.5)                  # allocations 0, 1 see tomorrow
    cols = {"fx": fx}
    defs = {"s1": grid.GridSeries("s1", "single", ("all", "3"), (None,), ("fx",), (None,))}
    lines_by = {}
    for d in (20, 30, 40):
        for unit in ("all", "3"):
            lines_by.setdefault(d, {})[(-1, unit)] = pd.DataFrame([dict(
                series="s1", kind="single", share_15=1.0, floor_15=2.0, sharpe_15=2.0, sd_daily_15=0.1, t_15=0.0,
                direction_15="momentum", feature_col_15="fx", partner_col_15=np.nan,
                share_12=0.0, floor_12=np.nan, sharpe_12=np.nan, sd_daily_12=np.nan, t_12=np.nan,
                direction_12=np.nan, feature_col_12=np.nan, partner_col_12=np.nan)])
    books, hold_rows, members = bk.build_books(fr, slot, group, slot, fr.bet, lines_by, [-1], cols, defs, hold=25,
                                               log=None)
    assert len(books[(-1, "15")]) == 6 and books[(-1, "12")] == []          # 3 decisions x (A, B in group 3)
    assert hold_rows[(0, "all")].tolist() == np.flatnonzero((slot >= 20) & (slot < 45)).tolist()
    assert all(np.isinf(b.t_half).all() for b in books[(-1, "15")])         # it never loses: no stops
    assert len(members) == 6 and {m["position"] for m in members} == {1}
    base = np.where(ret1 < 0, -1, 1).astype(np.int8)
    tot = bk.totals_for(books[(-1, "15")], hold_rows, slot, len(slot))
    for version in ("A3", "Ball"):
        for voting in bk.VOTINGS:
            calls = bk.calls_from_total(tot[(version, voting, True)], base)
            seen = (slot >= 20) & (alloc < 2)
            assert np.array_equal(calls[seen], 2 * y[seen] - 1)              # the truth where it votes
            assert np.array_equal(calls[~seen], base[~seen])                 # sign(RET_1) elsewhere
    assert np.allclose(tot[("A3", "equal", False)][(slot >= 40) & (slot < 45) & (alloc < 2)] ** 2, 9.0)  # 3 live
    gr = bk.Grader(slot, slot, fr.bet, group, np.arange(60), 20)
    calls = bk.calls_from_total(tot[("A3", "equal", False)], base)
    m, p, e = bk.walk_metrics(gr, calls, tot[("A3", "equal", False)], base, gr.daily(base), gr.daily(np.ones(len(slot))))
    assert m["acc_excess"] > 0.2 and m["sharpe_excess"] > 0 and np.isclose(m["voted"], 0.5)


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
