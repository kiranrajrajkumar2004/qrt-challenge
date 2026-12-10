"""Checks for screen_pairs.py on made-up data with known answers. Run: python test_screen_pairs.py"""
import numpy as np
import pandas as pd

import pairs
import screen as scr
import screen_pairs as sp


def edge_by_screen(v, y):
    """The singles screen's tail edge of v (NaN = no value), for comparison."""
    m = {"all": np.ones(len(v), dtype=bool)}
    b, _ = scr.set_buckets(v, m)
    t = scr.tails(b["all"], y, m["all"])
    return t[2] - t[3]


def edge_fast(idx, nu, y01):
    return sp.edge_from(*sp.counts(idx, y01, nu))[0]


def test_edges_match_the_singles_buckets():
    rng = np.random.default_rng(1)
    for v in (rng.uniform(size=5000), np.round(rng.uniform(size=5000), 1), rng.integers(0, 4, 5000) / 3):
        v = np.where(rng.uniform(size=5000) < 0.1, np.nan, v)            # some missing values, many ties
        y = (rng.uniform(size=5000) < 0.5 + 0.2 * (np.nan_to_num(v) - 0.5)).astype(np.int64)
        idx, nu = sp.value_index(v)
        assert np.isclose(edge_fast(idx, nu, y), edge_by_screen(v, y.astype(float)), atol=1e-12)
        half = rng.uniform(size=5000) < 0.5                                # a conditioner pair: the half's rows only
        assert np.isclose(edge_fast(np.where(half, idx, nu), nu, y),
                          edge_by_screen(np.where(half, v, np.nan), y.astype(float)), atol=1e-12)


def test_flip_index_matches_the_8_dec_flip():
    rng = np.random.default_rng(2)
    x = np.where(rng.uniform(size=4000) < 0.05, np.nan, (rng.integers(0, 50, 4000) + 0.5) / 50)
    q = rng.uniform(size=4000)
    q[:100], q[100:200] = 0.5, np.nan                                      # partner at its middle, and missing
    y = (rng.uniform(size=4000) < 0.5).astype(np.int64)
    fi, nu = sp.flip_index(x)
    direct = pairs.flipped(x, q)
    idx, nu2 = sp.value_index(direct)
    assert np.isclose(edge_fast(sp.flip_place(fi, nu, sp.code_of(q)), nu, y), edge_fast(idx, nu2, y), atol=1e-12)
    assert np.isclose(edge_fast(idx, nu2, y), edge_by_screen(direct, y.astype(float)), atol=1e-12)


def panel(n_alloc=12, n_days=120, seed=3):
    rng = np.random.default_rng(seed)
    alloc = np.tile(np.arange(n_alloc), n_days)
    day = np.repeat(np.arange(n_days), n_alloc)
    group = alloc % 2 + 1
    cell = pd.factorize(day * 10 + group)[0]
    return rng, alloc, day, group, cell


def test_copies_keep_missing_rows_and_each_unit_s_values():
    rng, alloc, day, group, cell = panel()
    ctx = sp.make_context(alloc, day, cell, group, day, 5, seed=4)
    v = np.where(rng.uniform(size=len(alloc)) < 0.3, np.nan, rng.uniform(size=len(alloc)))
    real = sp.code_of(v)
    codes = sp.copy_codes(v, "row", 5, ctx)
    for c in codes:
        assert np.array_equal(c == sp.MISSING, real == sp.MISSING)         # missing rows stay missing
        for a in range(12):                                                # each allocation keeps its own values
            assert sorted(c[alloc == a]) == sorted(real[alloc == a])
    assert not np.array_equal(codes[0], codes[1])
    blocks = sp.copy_codes(((day // 30) % 2).astype(float) * 0.8 + 0.1, "row", 5, ctx)   # blocks arrive whole
    for c in blocks:
        for a in range(12):
            assert all(len(set(c[(alloc == a) & (day // 30 == b)])) == 1 for b in range(4))
    cv = rng.uniform(size=cell.max() + 1)                                  # a group's partner: one value per cell
    cv[rng.uniform(size=len(cv)) < 0.2] = np.nan
    vc = cv[cell]
    for c in sp.copy_codes(vc, "cell", 5, ctx):
        assert np.array_equal(c == sp.MISSING, np.isnan(vc))
        assert all(len(set(c[cell == k])) == 1 for k in range(cell.max() + 1))   # whole cells move
        for g in (1, 2):
            assert sorted(c[group == g]) == sorted(sp.code_of(vc)[group == g])


def test_swap_keeps_each_cell_and_is_the_same_every_day():
    rng, alloc, day, group, cell = panel()
    ctx = sp.make_context(alloc, day, cell, group, day, 5, seed=5)
    trait = np.where(np.arange(12) % 4 < 2, 0.8, 0.2)[alloc]               # an allocation's trait, fixed over days
    trait[0] = np.nan                                                       # one missing row stays missing
    for c in sp.copy_codes(trait, "swap", 5, ctx):
        assert c[0] == sp.MISSING and (c[1:] != sp.MISSING).all()
        for k in range(cell.max() + 1):                                    # a value stays in its (TS, GROUP) cell
            assert sorted(c[cell == k]) == sorted(sp.code_of(trait)[cell == k])
        later = day >= 1                                                    # day 0 lost a row; then one fixed swap
        per_alloc = pd.Series(c[later]).groupby(alloc[later]).nunique()
        assert (per_alloc == 1).all()


def test_market_copies_move_whole_dates():
    """A market partner (one value per date, like report day): whole dates move, in 30-slot blocks."""
    rng, alloc, day, group, cell = panel()
    ctx = sp.make_context(alloc, day, cell, group, day, 20, seed=6)
    report = np.where(day % 7 == 2, 1.0, 0.1)                               # one day in seven
    codes = sp.copy_codes(report, "ts", 20, ctx)
    for c in codes:
        assert all(len(set(c[day == d])) == 1 for d in range(120))           # a date keeps one value
        assert sorted(c) == sorted(sp.code_of(report))                        # the same dates, moved
    assert np.mean([np.mean(c[report == 1.0] == sp.TOP) for c in codes]) < 0.6   # mostly onto other dates


def test_choice_1_off_moves_missing_rows_too():
    rng, alloc, day, group, cell = panel()
    ctx = sp.make_context(alloc, day, cell, group, day, 5, seed=7)
    v = np.where(rng.uniform(size=len(alloc)) < 0.5, np.nan, rng.uniform(size=len(alloc)))
    moved = sp.copy_codes(v, "row", 5, ctx, move_missing=True)
    kept = sp.copy_codes(v, "row", 5, ctx)
    real_missing = np.isnan(v)
    assert all(np.array_equal(c == sp.MISSING, real_missing) for c in kept)
    assert any(not np.array_equal(c == sp.MISSING, real_missing) for c in moved)
    for c in moved:                                                         # each allocation keeps its own readings
        for a in range(12):
            assert sorted(c[alloc == a]) == sorted(sp.code_of(v)[alloc == a])


def synth(n_alloc=40, n_slots=900, seed=4):
    rng = np.random.default_rng(seed)
    alloc = np.repeat(np.arange(n_alloc), n_slots)
    slot = np.tile(np.arange(n_slots), n_alloc)
    group = alloc % 4 + 1
    cell = slot * 10 + group
    return rng, alloc, slot, group, cell


def run(v, q, y, alloc, slot, group, cell, forms, n_copies=100, seed=6):
    ctx = sp.make_context(alloc, slot, cell, group, slot, n_copies, seed)
    third = np.minimum(slot // 300, 2).astype(np.int8)
    tries = []
    for f in forms:
        idx, nu = sp.flip_index(v) if f == "flip" else sp.value_index(v)
        tries.append(dict(form=f, idx=idx, nu=nu))
    codes = sp.copy_codes(q, "row", n_copies, ctx)
    reals, cop = sp.run_partner(y, third, (group - 1).astype(np.int8), 4, True, sp.code_of(q), codes, tries)
    out = []
    for r, ce in zip(reals, cop):
        gain = abs(r["edge"]) - abs(r["edge_base"])
        out.append(dict(r, gain=gain, beaten=int(np.sum(gain > np.abs(ce) - abs(r["edge_base"])))))
    return out


def test_planted_pair_passes():
    """Momentum where the partner is high, reversal where it is low: no edge alone, a big one in the pair."""
    rng, alloc, slot, group, cell = synth()
    v, q = rng.uniform(size=len(slot)), rng.uniform(size=len(slot))
    s = np.where(q > 0.5, 1.0, -1.0)
    y = (rng.uniform(size=len(slot)) < 0.5 + 0.2 * s * (v - 0.5)).astype(np.int64)
    flip, top, bottom = run(v, q, y, alloc, slot, group, cell, ("flip", "top", "bottom"))
    assert abs(flip["edge_base"]) < 0.04                                    # nothing alone
    assert flip["edge"] > 0.15 and flip["beaten"] >= 95 and flip["thirds_ok"] and flip["cross_ok"], flip
    assert top["edge"] > 0.15 and top["beaten"] >= 95, top                   # momentum in the top half
    assert bottom["edge"] < -0.15 and bottom["beaten"] >= 95, bottom         # reversal in the bottom half


def test_alone_is_measured_where_the_partner_has_a_reading():
    """A partner that is missing where the feature works best: its gain must not count that."""
    rng, alloc, slot, group, cell = synth(seed=9)
    v = rng.uniform(size=len(slot))
    there = rng.uniform(size=len(slot)) < 0.3                              # the partner has a reading on 30%
    y = (rng.uniform(size=len(slot)) < 0.5 + np.where(there, 0.3, 0.02) * (v - 0.5)).astype(np.int64)
    q = np.where(there, rng.uniform(size=len(slot)), np.nan)               # and says nothing where it has one
    (top,) = run(v, q, y, alloc, slot, group, cell, ("top",))
    assert top["edge_base"] > 0.2 and abs(top["gain"]) < 0.05 and top["beaten"] < 95, top


def test_noise_partner_rarely_passes_and_the_copies_are_fair():
    """A feature with a real edge alone and 20 partners with no link: the gain beats about half the copies."""
    rng, alloc, slot, group, cell = synth(seed=6)
    v = rng.uniform(size=len(slot))
    y = (rng.uniform(size=len(slot)) < 0.5 + 0.1 * (v - 0.5)).astype(np.int64)
    res = [run(v, rng.uniform(size=len(slot)), y, alloc, slot, group, cell, ("top",), seed=i)[0] for i in range(20)]
    beaten = np.array([r["beaten"] for r in res])
    assert sum(b >= 95 for b in beaten) <= 2, beaten
    assert 30 <= beaten.mean() <= 70, beaten


def judge_fixture(real_edges, base, cop, written=None, alone_all=None, alone_all_rows=False):
    lab = [("sweep", None, None, f"f{j}", "top") for j in range(len(real_edges))]
    lines = [dict(edge=e, edge_base=base, rows=1000, rows_base=2000, thirds_ok=True, cross_ok=True)
             for e in real_edges]
    if written is not None:
        lab.append(("written", "P1", None, "f0", "top"))
        lines.append(dict(edge=written[0], edge_base=base, rows=1000, rows_base=2000, thirds_ok=True, cross_ok=True))
        cop = np.vstack([cop, written[1]])
    alone = {("all", f"f{j}"): base if alone_all is None else alone_all for j in range(len(real_edges))}
    return sp.judge([("c1", {"all": lab})], [{"all": (lines, cop)}], alone, {"all": np.arange(5000)},
                    {"c1": (0.5, 0.5)}, {"c1": "row"}, alone_all_rows)


def test_choice_2_off_measures_alone_on_all_rows():
    """The same pair: against its feature on the partner's rows (0.08) or on every row (0.03)."""
    cop = np.full((1, 100), 0.085)
    _, on = judge_fixture([0.09], 0.08, cop, alone_all=0.03)
    _, off = judge_fixture([0.09], 0.08, cop, alone_all=0.03, alone_all_rows=True)
    assert np.isclose(on["gain"].iloc[0], 0.01) and np.isclose(on["edge_base"].iloc[0], 0.08)
    assert np.isclose(off["gain"].iloc[0], 0.06) and np.isclose(off["edge_base"].iloc[0], 0.03)
    assert np.isclose(off["edge_base_partner_rows"].iloc[0], 0.08)


def test_sweep_is_judged_against_the_best_copy_over_its_tries():
    """A sweep try must beat each copy's best gain over the set's tries; a written pair only its own copies."""
    rng = np.random.default_rng(8)
    n_tries, n_cop = 40, 100
    real_edges = np.r_[0.02 + rng.normal(0, 0.004, n_tries - 1), 0.06]     # the last try is real
    cop = 0.02 + rng.normal(0, 0.004, (n_tries, n_cop))
    w_edge = 0.02 + 2.5 * 0.004                                            # beats about 99 of its own copies
    w, sw = judge_fixture(real_edges, 0.02, cop, written=(w_edge, cop[0]))
    for col in ("passes_as_written", "passes"):
        assert sw[col].iloc[-1] and sw[col].iloc[:-1].sum() <= 1, sw[["edge", col]]
    best = np.max(np.abs(cop) - 0.02, axis=0)                              # each copy's best over the 40 tries
    assert sw["copies_beaten_as_written"].iloc[0] == int(np.sum(abs(real_edges[0]) - 0.02 > best))
    assert w["copies_beaten"].iloc[0] == int(np.sum(abs(w_edge) - 0.02 > np.abs(cop[0]) - 0.02))
    assert bool(w["passes"].iloc[0]) and w["copies_beaten"].iloc[0] > sw["copies_beaten_as_written"].iloc[:-1].max()


def test_standardized_bar_is_not_set_by_the_noisiest_tries():
    """20 quiet tries, 19 noisy ones, and one quiet try with a real gain of 5 of its own spreads: only the
    standardized bar lets it through; the noise passes neither."""
    rng = np.random.default_rng(9)
    spread = np.r_[np.full(20, 0.002), np.full(19, 0.02), 0.002]
    cop = 0.03 + rng.normal(0, 1, (40, 100)) * spread[:, None]
    real_edges = 0.03 + rng.normal(0, 1, 40) * spread
    real_edges[-1] = 0.03 + 5 * 0.002
    _, sw = judge_fixture(real_edges, 0.03, cop)
    assert sw["passes"].iloc[-1] and not sw["passes_as_written"].iloc[-1]
    assert sw["passes"].iloc[:-1].sum() <= 1 and sw["passes_as_written"].iloc[:-1].sum() <= 1


def test_a_pair_worse_than_its_feature_alone_fails():
    """A flip that halves a strong edge beats copies that wipe it out, but loses to the feature alone."""
    rng = np.random.default_rng(10)
    cop = rng.normal(0, 0.005, (1, 100))                                   # random flips: the edge is gone
    w, _ = judge_fixture([0.0], 0.08, np.zeros((1, 100)), written=(0.04, cop[0]))
    assert w["copies_beaten"].iloc[0] == 100 and not w["beats_alone"].iloc[0] and not w["passes"].iloc[0]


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
