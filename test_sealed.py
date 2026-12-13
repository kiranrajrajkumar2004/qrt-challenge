"""Checks for sealed.py on made-up data with known answers. Nothing here reads X_train. Run: python test_sealed.py"""
import gc
import os
import tempfile
from dataclasses import replace

import numpy as np
import pandas as pd

import features as ft
import models as md
import scoring as sc
import sealed as se
import test_models as tm

RET, SVOL = ft.RET, ft.SVOL


def _write(folder, name, text):
    path = os.path.join(folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path


def _stops(fn, *args, has=(), lacks=(), **kw):
    try:
        fn(*args, **kw)
    except SystemExit as e:
        msg = str(e)
        assert all(h in msg for h in has) and not any(x in msg for x in lacks), msg
        return msg
    raise AssertionError("it did not stop")


# ---------------------------------------------------------------- the gate

def test_gate_needs_the_freeze_table_the_same_hashes_and_no_report():
    with tempfile.TemporaryDirectory() as tmp:
        files = ("a.py", "results/b.csv")
        _write(tmp, "a.py", "x = 1\n")
        _write(tmp, "results/b.csv", "k\n1\n")
        h = se.hash_table(tmp, files)
        lines = "\n".join(f"{v}  {k}" for k, v in h.items())
        _write(tmp, "CLAUDE.md", f"# Notes\n\n## Other\n\n{lines}\n")          # hashes, but not under "## Freeze"
        _stops(se.check_freeze, tmp, files, ("a.py",), has=("no freeze table",))
        _write(tmp, "CLAUDE.md", f"# Notes\n\n## Freeze\n\n```text\n{lines}\n```\n\n## Later\n\nmore\n")
        assert se.read_freeze(os.path.join(tmp, "CLAUDE.md")) == h
        assert se.check_freeze(tmp, files, ("a.py",)) == h
        _write(tmp, "a.py", "x = 2\n")                                         # changed after the freeze
        _stops(se.check_freeze, tmp, files, ("a.py",), has=("a.py",), lacks=("b.csv",))
        _write(tmp, "a.py", "x = 1\n")
        only_a = "\n".join(f"{v}  {k}" for k, v in h.items() if k == "a.py")
        _write(tmp, "CLAUDE.md", f"## Freeze\n\n{only_a}\n")                   # a file missing from the table
        _stops(se.check_freeze, tmp, files, ("a.py",), has=("results/b.csv",))
        _write(tmp, "CLAUDE.md", f"## Freeze\n\n{lines}\n")
        assert se.check_freeze(tmp, files, ("a.py",)) == h
        _write(tmp, "results/sealed_report.md", "done\n")                       # the run has been made
        _stops(se.check_freeze, tmp, files, ("a.py",), has=("once",))


def test_frozen_files_exist_and_the_code_list_is_the_import_graph():
    for name in se.FROZEN:
        assert os.path.exists(os.path.join(se.HERE, name)), name
    loaded = se.local_modules()
    assert set(se.CODE) <= loaded, set(se.CODE) - loaded
    assert loaded - set(se.CODE) <= {"test_sealed.py", "test_models.py"}, loaded - set(se.CODE)


FOUR = ("ridge_600", "ridge_all", "hier_600", "hier_all")     # the 12 Dec passes, for the general rules


def test_the_locked_pick_passed_its_dev_exam_and_the_calendar():
    assert se.CANDIDATES == ("ridge_600",)                                     # locked in (Kiran, 13 Dec)
    assert set(se.CANDIDATES) <= set(se.passed_dev_exam())                    # its 12 Dec exam
    assert se.REPORTED == ("ridge_all", "hier_600", "hier_all", "ens_600")    # report only (Kiran, 13 Dec)
    assert not set(se.REPORTED) & set(se.CANDIDATES) and se.LINES[:5] == se.CANDIDATES + se.REPORTED
    dp = se.dev_passes()                                                      # every model line passed a dev exam
    assert dp["ridge_600"] == (True, True) and dp["hier_600"] == (True, False) and dp["ens_600"] == (False, True)
    assert all(any(dp[t]) for t in se.MODEL_LINES)
    assert se.walk_tries(se.MODEL_LINES) == ("ridge_600", "ridge_all", "hier_600", "hier_all")
    cfg = md.Config(first=se.FIRST, last_slot=se.LAST_SLOT)
    assert cfg.decisions() == tuple(range(2028, 2470, 21)) and len(cfg.decisions()) == 22
    dec = se.book_decisions(cfg)
    assert dec == tuple(range(1923, 2470, 21)) and len(dec) == 27
    for s in range(se.GRADED[0], se.GRADED[1] + 1):                           # six live books on every graded slot
        assert sum(d <= s < d + 126 for d in dec) == 6
    assert se.CHECK_DECISION in dec and se.CHECK_DECISION + 21 > 2015


# ---------------------------------------------------------------- the rows

def test_load_all_reads_every_row_and_stops_on_bad_files():
    X, target, date, date_slot = tm.world(n_slots=50, per_group=2, joins={3: 0, 1: 20})
    X = X.drop(columns=["slot", "target"])
    order = pd.DataFrame({"TS": [f"D{t:04d}" for t in range(50)], "time": np.arange(50), "run": 0, "pos_in_run": 0,
                          "allocations": 0, "groups": 0, "block": np.where(np.arange(50) < 40, "dev", "sealed"),
                          "fold": -1})
    y = pd.DataFrame({"ROW_ID": X["ROW_ID"], "target": target})

    def files(tmp, X=X, y=y, order=order):
        X.to_csv(os.path.join(tmp, se.DATA[0]), index=False)
        y.to_csv(os.path.join(tmp, se.DATA[1]), index=False)
        order.to_csv(os.path.join(tmp, "qrt_date_order.csv"), index=False)
    with tempfile.TemporaryDirectory() as tmp:
        files(tmp)
        rows = se.load_all(tmp)
        assert len(rows.X) == len(X) and len(rows.dates) == 50 and rows.X["time"].max() == 49
        assert np.allclose(rows.target, target) and np.array_equal(rows.X["ROW_ID"].to_numpy(), X["ROW_ID"].to_numpy())
        assert np.array_equal(rows.dates["time"].to_numpy(), np.arange(50))
        y2 = y.copy()
        y2.loc[5, "target"] = np.nan
        files(tmp, y=y2)
        _stops(se.load_all, tmp, has=("a target is missing",))
        X2 = X.copy()
        X2.loc[X2.index[X2["ALLOCATION"] == X2["ALLOCATION"].iloc[0]][0], "GROUP"] = 4
        files(tmp, X=X2)
        _stops(se.load_all, tmp, has=("changes group",))
        files(tmp, y=y.iloc[::-1])
        _stops(se.load_all, tmp, has=("not in the same order",))
        files(tmp, order=order.iloc[:-1])
        _stops(se.load_all, tmp, has=("date order file",))


def test_stand_in_copies_dev_slots_after_dev():
    X, target, date, date_slot = tm.world(n_slots=80, per_group=2, joins={3: 0, 1: 30})
    X = X.drop(columns=["slot", "target"])
    order = pd.DataFrame({"TS": [f"D{t:04d}" for t in range(80)], "time": np.arange(80), "fold": -1})
    dev = sc.make_dev(X, target, order)
    rows = se.stand_in(dev, lo=60, hi=79, to=80)
    old = dev.X[dev.X["time"] >= 60]
    t = rows.X["time"].to_numpy()
    assert len(rows.X) == len(dev.X) + len(old) and t.max() == 99 and (t >= 80).sum() == len(old)
    assert np.array_equal(rows.X["ROW_ID"].to_numpy()[:len(dev.X)], dev.X["ROW_ID"].to_numpy())
    new = rows.X[t >= 80]
    assert new["TS"].str.startswith("STANDIN_").all() and (new["ROW_ID"] >= se.ROW_ID_SHIFT).all()
    a = new.assign(k=new["ROW_ID"] - se.ROW_ID_SHIFT).sort_values("k")
    b = old.sort_values("ROW_ID")
    assert np.array_equal(a["k"].to_numpy(), b["ROW_ID"].to_numpy())
    assert np.allclose(a[RET].to_numpy(), b[RET].to_numpy(), equal_nan=True)
    assert np.array_equal(a["time"].to_numpy(), b["time"].to_numpy() + 20)
    tg = pd.Series(rows.target, index=rows.X["ROW_ID"].to_numpy())
    assert np.allclose(tg.loc[a["ROW_ID"].to_numpy()].to_numpy(),
                       pd.Series(dev.target, index=dev.X["ROW_ID"].to_numpy()).loc[b["ROW_ID"].to_numpy()].to_numpy())
    assert np.all(np.diff(rows.dates["time"].to_numpy()) >= 0) and len(rows.dates) == 100


# ---------------------------------------------------------------- the candidates

def test_fits_match_models_run_decision():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 30, 1: 50})
    ext = se.with_unknown(data)
    n = 0
    for d in cfg.decisions():
        for window in md.WINDOWS:
            models = ("ridge", "hier", "ens") if window == "600" else ("ridge", "hier")
            out = md.run_decision(data, d, window, cfg, models=models)
            rows = out["rows"]
            assert np.array_equal(rows, se.live_rows(data, d, cfg))
            if not len(rows):
                continue
            p = {}
            for model in ("ridge", "hier"):
                p[model] = se.Fit(ext, d, window, model, cfg).predict(data.S[rows], data.alloc[rows],
                                                                       data.group[rows], data.s[rows])
                assert np.allclose(p[model], out["probs"][model][md.WRITTEN], atol=1e-6), (d, window, model)
                n += 1
            if "ens" in models:                     # ens_600: the mean of its parts, as models.py's blend
                assert np.allclose((p["ridge"] + p["hier"]) / 2, out["probs"]["ens"][md.WRITTEN], atol=1e-6)
    assert n >= 4 * len(cfg.decisions()) - 4


def test_the_blend_line_is_the_mean_of_its_parts():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 30, 1: 50})
    ext = se.with_unknown(data)
    P, info = se.model_walk(ext, cfg, ("ens_600",))
    assert set(P) == {"ens_600"} and set(info["try"]) == {"ridge_600", "hier_600"}     # its parts are fitted
    assert len(info) == 2 * len(cfg.decisions())
    parts, _ = se.model_walk(ext, cfg, ("ridge_600", "hier_600"))
    want = (parts["ridge_600"] + parts["hier_600"]) / 2
    assert np.array_equal(np.isnan(P["ens_600"]), np.isnan(want)) and np.allclose(P["ens_600"], want, equal_nan=True)
    both, info2 = se.model_walk(ext, cfg, se.MODEL_LINES)
    assert list(both) == list(se.MODEL_LINES) and len(info2) == 4 * len(cfg.decisions())   # each part fitted once
    assert np.allclose(both["ens_600"], want, equal_nan=True)


def test_check_probs_reads_both_dev_files_and_the_blend():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 30, 1: 50})
    ext = se.with_unknown(data)
    d = 120
    rows = se.live_rows(data, d, cfg)
    assert len(rows)
    n = len(data.slot)
    arr = {}
    for tr in ("ridge_600", "ridge_all", "hier_600", "hier_all"):
        model, window = tr.split("_")
        a = np.full((3, n), np.nan, np.float32)
        a[md.WRITTEN, rows] = se.Fit(ext, d, window, model, cfg).predict(data.S[rows], data.alloc[rows],
                                                                        data.group[rows], data.s[rows])
        arr[tr] = a
    ens = np.full((3, n), np.nan, np.float32)
    ens[md.WRITTEN] = (arr["ridge_600"][md.WRITTEN].astype(float) + arr["hier_600"][md.WRITTEN]) / 2
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        f1, f2 = os.path.join(tmp, "probs.npz"), os.path.join(tmp, "probs_extra.npz")
        np.savez_compressed(f1, row_id=np.asarray(data.row_id), **arr)
        np.savez_compressed(f2, row_id=np.asarray(data.row_id), ens_600=ens)
        got = se.check_probs(ext, cfg, d, paths=(f1, f2))
        assert list(got) == list(se.MODEL_LINES)
        for tr, (k, dmax) in got.items():
            assert k == len(rows) and dmax < se.TOLERANCE, (tr, k, dmax)
        off = dict(arr, hier_all=arr["hier_all"] + np.float32(1e-3))
        np.savez_compressed(f1, row_id=np.asarray(data.row_id), **off)
        assert se.check_probs(ext, cfg, d, paths=(f1, f2))["hier_all"][1] > 5e-4                  # a change shows
        got = se.check_probs(ext, cfg, d, paths=(f1,))                       # no file has ens_600
        assert got["ens_600"][0] == 0 and np.isnan(got["ens_600"][1]) and got["ridge_600"][0] == len(rows)
        assert se.check_probs(ext, cfg, d, paths=(os.path.join(tmp, "none.npz"),)) is None
        gc.collect()


def test_walk_calls_only_after_each_decision_in_groups_with_history():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 30, 1: 50})
    tries = ("ridge_600", "hier_all")
    P, info = se.model_walk(se.with_unknown(data), cfg, tries)
    slot, grp = np.asarray(data.slot), np.asarray(data.group)
    for p in P.values():
        has = np.isfinite(p)
        assert not has[slot < cfg.first].any() and has[(grp == 3) & (slot >= cfg.first)].all()
        assert not has[(grp == 2) & (slot < 90)].any() and has[(grp == 2) & (slot >= 90)].all()   # 30 + 60
        assert not has[(grp == 1) & (slot < 110)].any() and has[(grp == 1) & (slot >= 110)].all()  # 50 + 60
    assert len(info) == len(tries) * len(cfg.decisions())
    d = 120                                     # scrambled targets from slot d on: the calls at d stay
    later = slot >= d
    tg = np.asarray(data.target).copy()
    tg[later] = np.random.default_rng(3).permutation(tg[later])
    scr = replace(data, target=tg, label=md.continued(tg, np.asarray(data.s)))
    P2, _ = se.model_walk(se.with_unknown(scr), cfg, tries)
    m = (slot >= d) & (slot < d + cfg.step)
    for tr in tries:
        assert np.allclose(P[tr][m], P2[tr][m])
        assert not np.allclose(P[tr][slot >= d + cfg.step], P2[tr][slot >= d + cfg.step], equal_nan=True)


def test_an_unknown_allocation_takes_its_groups_values():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 0})
    ext = se.with_unknown(data)
    n_a = len(names)
    slot, grp = np.asarray(data.slot), np.asarray(data.group)
    r1, tg = np.asarray(data.r1), np.asarray(data.target)
    f = se.Fit(ext, 150, "600", "ridge", cfg)
    h = se.Fit(ext, 150, "600", "hier", cfg)
    nums = h.fit.numbers(1.0)
    for g in (2, 3):
        m = (slot >= 90) & (slot < 150) & (grp == g)
        assert np.isclose(f.ft22[n_a + g - 1], np.corrcoef(r1[m], tg[m])[0, 1])
        assert np.isclose(f.drift[n_a + g - 1], np.mean(tg[m] > 0))
        assert np.allclose(nums[n_a + g - 1], h.fit.beta_g[g])
    known = se.Fit(data, 150, "600", "ridge", cfg)               # the extra allocations change nothing else
    assert np.allclose(known.ft22, f.ft22[:n_a]) and np.allclose(known.drift, f.drift[:n_a])


def test_the_last_fit_reads_only_its_window_and_the_file():
    cfg = tm.small_cfg()
    data, names, X = tm.world_data(cfg, joins={3: 0, 2: 0, 1: 0})
    ext = se.with_unknown(data)
    Xt = X[X["slot"] == cfg.last_slot].drop(columns=["slot", "target"]).copy()
    Xt["TS"], Xt["ROW_ID"] = "T0", Xt["ROW_ID"] + 10 ** 6
    new = Xt.iloc[[0]].assign(ALLOCATION="NEW", GROUP=3, ROW_ID=2 * 10 ** 6)
    Xt = pd.concat([Xt, new], ignore_index=True)
    calls, p, s, f = se.test_calls(ext, names, Xt, "ridge_600", cfg)
    assert f.d == cfg.last_slot + 1 and f.lo == f.d - cfg.window and np.isfinite(p).all()
    assert np.array_equal(calls, md.model_calls(p, s)) and np.array_equal(s, md.direction(Xt["RET_1"]))
    S_t, _ = md.build_inputs(Xt)                                  # the new allocation: group 3's T
    T_new = np.column_stack([f.ft22[[len(names) + 2]], md.turn(f.drift[[len(names) + 2]], s[-1:])])
    assert np.isclose(p[-1], f.fit.predict(md.linear_inputs(S_t[-1:], T_new), md.WRITTEN)[0])
    slot = np.asarray(data.slot)

    def flipped_targets(mask):
        tg = np.asarray(data.target).copy()
        tg[mask] = -tg[mask]
        return se.with_unknown(replace(data, target=tg, label=md.continued(tg, np.asarray(data.s))))
    _, p_early, _, _ = se.test_calls(flipped_targets(slot < f.lo), names, Xt, "ridge_600", cfg)
    assert np.allclose(p, p_early)                                 # before the window: never read
    _, p_window, _, _ = se.test_calls(flipped_targets(slot >= f.lo), names, Xt, "ridge_600", cfg)
    assert not np.allclose(p, p_window)
    calls0, p0, s0, f0 = se.test_calls(ext, names, Xt, None, cfg)  # no pick: sign(RET_1)
    assert f0 is None and np.array_equal(calls0, s0) and np.isnan(p0).all()
    _, p_h, _, f_h = se.test_calls(ext, names, Xt, "hier_all", cfg)
    assert f_h.lo == 0 and np.isfinite(p_h).all()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "sub.csv")
        se.write_submission(path, Xt["ROW_ID"], calls)
        with open(path, "rb") as fh:
            text = fh.read().decode()
        assert text.startswith("ROW_ID,prediction\n") and "\r" not in text
        sub = pd.read_csv(path)
        assert list(sub["ROW_ID"]) == list(Xt["ROW_ID"]) and set(sub["prediction"]) <= {0, 1}
        assert np.array_equal(sub["prediction"].to_numpy(), (calls > 0).astype(int))
    try:
        se.test_calls(data, names, Xt, "ridge_600", cfg)
        raise AssertionError("test_calls took data without the extra allocations")
    except ValueError:
        pass


# ---------------------------------------------------------------- grading, the placebo and the pick

def test_grade_by_hand():
    date = np.array([0, 0, 0, 0, 1, 1])
    slot = np.array([2040] * 4 + [2300] * 2)
    group = np.array([1, 1, 3, 3, 1, 3])
    target = np.array([0.01, -0.01, 0.02, 0.02, -0.03, 0.01])     # bets +1 -1 +1 +1 -1 +1
    base = np.array([1, 1, -1, 1, -1, -1])
    gr = se.Grade(date, slot, group, target, base, np.array([2040, 2300]))
    assert np.allclose(gr.base_daily, [0.0, 0.0]) and np.allclose(gr.a1_daily, [0.5, 0.0])
    m, p, e = gr.line(np.array([1, -1, 1, 1, -1, -1]))            # rows 1 and 2 flipped, both right
    assert np.allclose(p, [1.0, 0.0]) and np.allclose(e, [1.0, 0.0])
    assert np.isclose(m["acc"], 5 / 6) and np.isclose(m["points"], 100 * (5 / 6 - 3 / 6))
    assert np.isclose(m["sharpe_excess"], 0.5 / np.sqrt(0.5) * np.sqrt(252)) and np.isclose(m["t_excess"], 1.0)
    assert np.isclose(m["corr_always1"], 1.0) and np.isclose(m["up"], 0.5)
    assert np.isclose(m["flipped"], 2 / 6) and np.isclose(m["flips_right"], 1.0)
    assert np.isclose(m["points_half1"], 50.0) and np.isclose(m["points_half2"], 0.0)
    assert np.isclose(m["points_g1"], 100 / 3) and np.isclose(m["points_g3"], 100 / 3) and np.isnan(m["points_g2"])
    assert np.isclose(m["sharpe_excess_g1"], 0.5 / np.sqrt(0.5) * np.sqrt(252))
    m0, _, e0 = gr.line(base)
    assert m0["points"] == 0 and m0["sharpe_excess"] == 0 and np.isnan(m0["flips_right"]) and not e0.any()


def test_placebo_information():
    slot = np.arange(2036, 2486)
    rng = np.random.default_rng(0)
    E = {"ridge_600": 0.02 + rng.normal(0, 0.01, len(slot)), "ridge_all": np.zeros(len(slot)),
         "hier_600": rng.normal(0, 0.01, len(slot)), "hier_all": rng.normal(0, 0.01, len(slot)),
         "always 1": rng.normal(-0.01, 0.01, len(slot))}
    beaten, bar, cb = se.placebo_info(E, slot, candidates=FOUR)
    assert beaten["ridge_600"] == 1000 and beaten["ridge_all"] == 0 and beaten["always 1"] < 50
    assert set(cb) == set(FOUR) and cb["ridge_600"] == 1000 and cb["ridge_all"] == 0
    signs = md.placebo_signs(slot, 1000, 42)
    best = np.max(np.stack([md.sharpe_rows(signs * E[c]) for c in FOUR]), axis=0)
    assert np.isclose(bar, np.sort(best)[949]) and bar > 0
    one, bar1, cb1 = se.placebo_info(E, slot)                                 # the locked-in pick alone
    assert one == beaten and set(cb1) == {"ridge_600"} and cb1["ridge_600"] == beaten["ridge_600"]
    assert np.isclose(bar1, np.sort(md.sharpe_rows(signs * E["ridge_600"]))[949])


def test_the_pick_rule():
    def n(sh, corr):
        return {"sharpe_excess": sh, "corr_always1": corr}
    nums = {"ridge_600": n(0.5, 0.2), "ridge_all": n(0.9, 0.6), "hier_600": n(0.7, 0.3), "hier_all": n(-0.1, 0.1)}
    assert se.pick_of(nums, FOUR) == "hier_600"                  # ridge_all rides always 1
    assert se.pick_of(nums) == "ridge_600"                       # locked in: a better try is not picked
    nums["hier_600"] = n(0.5, 0.3)
    assert se.pick_of(nums, FOUR) == "ridge_600"                 # a tie goes to the earlier
    for cands in (FOUR, se.CANDIDATES):
        assert se.pick_of({k: n(-0.2, 0.1) for k in cands}, cands) is None
        assert se.pick_of({k: n(0.0, 0.1) for k in cands}, cands) is None   # above 0, not at 0
        assert se.pick_of({k: n(1.0, np.nan) for k in cands}, cands) is None
        assert se.pick_of({k: n(1.0, 0.5) for k in cands}, cands) is None   # under 0.5, not at it
        assert se.pick_of({}, cands) is None
    assert se.pick_of({"ridge_600": n(-0.1, 0.1), "hier_all": n(2.0, 0.1)}) is None   # locked: sign(RET_1)
    assert se.pick_of({"Ball at 1.2": n(9.0, 0.1), "ridge_all": n(0.1, 0.1)}, FOUR) == "ridge_all"   # never a yardstick


# ---------------------------------------------------------------- the books' glue and the checks

def test_roundtrip_and_same_table():
    df = pd.DataFrame({"decision": [600, 600], "unit": [3, "all"], "series": ["f09", "P4"],
                       "floor_12": [1.23456789, np.nan], "partner_col_12": ["", "f20"], "best_floor": [-np.inf, 2.0]})
    r = se.roundtrip(df)
    assert list(r["unit"]) == ["3", "all"] and r["floor_12"].iloc[0] == 1.23457 and np.isnan(r["floor_12"].iloc[1])
    assert pd.isna(r["partner_col_12"].iloc[0]) and r["partner_col_12"].iloc[1] == "f20"
    assert r["best_floor"].iloc[0] == -np.inf
    key = ["decision", "unit", "series"]
    ok, n, bad = se.same_table(r, r.iloc[::-1].copy(), key)
    assert ok and n == 2 and not bad
    c = r.copy()
    c.loc[0, "floor_12"] = 1.3
    assert se.same_table(r, c, key)[2] == ["floor_12"]
    c = r.copy()
    c.loc[1, "partner_col_12"] = "f22"
    assert se.same_table(r, c, key)[2] == ["partner_col_12"]
    assert "best_floor" in se.same_table(r, r.drop(columns=["best_floor"]), key)[2]
    assert se.same_table(r, r.iloc[:1], key)[2] == ["the line count"]
    assert se.same_table(r, c, key, columns=["floor_12"])[0]


def big_world(seed=0, per_group=3, joins=None, test_slots=(2495, 2510, 2530), drift_group=1, p_up=0.66,
              persist_group=3, p_keep=0.62):
    """Made-up rows on every slot 0-2485 (dev, embargo and a sealed block) and test rows after them. Group
    drift_group's allocations rise with chance p_up each day; group persist_group's keep yesterday's sign with chance
    p_keep; the others are coin flips. RET_k on slot t is the return k - 1 days back, the target the next one."""
    rng = np.random.default_rng(seed)
    joins = joins or {3: 0, 2: 493, 4: 533, 1: 991}
    n_slots, end = se.LAST_SLOT + 1, max(test_slots) + 2
    train, test, a = [], [], 0
    for g, start in joins.items():
        for _ in range(per_group):
            n = end - start + 21
            u = rng.uniform(size=n)
            if g == drift_group:
                sign = np.where(u < p_up, 1.0, -1.0)
            elif g == persist_group:
                sign = np.ones(n)
                for t in range(1, n):
                    sign[t] = sign[t - 1] if u[t] < p_keep else -sign[t - 1]
            else:
                sign = np.where(u < 0.5, 1.0, -1.0)
            r = np.abs(rng.normal(0, 0.01, n)) * sign
            for slots, out, with_target in ((np.arange(start, n_slots), train, True),
                                            (np.asarray(test_slots), test, False)):
                i = slots - start + 20
                df = pd.DataFrame(r[i[:, None] - np.arange(20)[None, :]], columns=RET)
                df["TS"] = [("D" if with_target else "T") + f"{t:04d}" for t in slots]
                df["GROUP"], df["ALLOCATION"] = g, f"A{a:02d}"
                if with_target:
                    df["target"] = r[i + 1]
                out.append(df)
            a += 1
    def rest(frame):
        sv = rng.normal(0, 1, (len(frame), 20))
        sv[rng.uniform(size=len(frame)) < 0.7, 0] = np.nan
        extra = pd.DataFrame(sv, columns=SVOL, index=frame.index)
        extra["MEDIAN_DAILY_TURNOVER"] = rng.lognormal(0, 1, len(frame))
        return pd.concat([frame, extra], axis=1)
    X, Xt = rest(pd.concat(train, ignore_index=True)), rest(pd.concat(test, ignore_index=True))
    X = X.sample(frac=1.0, random_state=1).reset_index(drop=True)
    X["ROW_ID"] = np.arange(len(X))
    Xt["ROW_ID"] = len(X) + np.arange(len(Xt))
    target = X.pop("target").to_numpy()
    order = pd.DataFrame({"TS": [f"D{t:04d}" for t in range(n_slots)], "time": np.arange(n_slots), "fold": -1})
    return sc.make_dev(X, target, order), Xt


def test_dev_stats_match_the_dev_runs():
    d = se.dev_stats()                                             # the committed dev results
    assert list(d) == list(se.LINES) and se.dev_dates() == 1441
    r = d["ridge_600"]
    assert np.isclose(r["acc"], 0.5206, atol=1e-4) and np.isclose(r["points"], 0.3906, atol=1e-4)
    assert np.isclose(r["sharpe_excess"], 1.3189, atol=1e-4) and np.isclose(r["t_excess"], 3.1539, atol=1e-4)
    assert np.isclose(d["ens_600"]["points"], 0.4245, atol=1e-4) and np.isclose(d["hier_all"]["t_excess"], 3.7089,
                                                                               atol=1e-4)
    b = d["sign(RET_1)"]
    assert np.isclose(b["acc"], 0.516686, atol=1e-6) and b["points"] == b["sharpe_excess"] == b["t_excess"] == 0
    for k in se.LINES:                                             # each line's points: its accuracy minus the baseline's
        assert np.isclose(d[k]["points"], (d[k]["acc"] - b["acc"]) * 100, atol=1e-5), k
    assert np.isclose(d["Ball at 1.2"]["points"], 0.174, atol=1e-3)                 # step 3's +0.17
    assert np.isclose(d["Ball at 1.2"]["sharpe_excess"], 0.4594, atol=1e-4)
    assert np.isclose(d["always 1"]["sharpe_excess"], -1.6544, atol=1e-4) and d["always 1"]["points"] < 0


def test_the_dev_against_sealed_table():
    row = dict(acc=0.52, points=0.3, sharpe_excess=1.6, t_excess=2.1, corr_always1=0.1, placebos_beaten=990,
               dev_acc=0.5206, dev_points=0.39, dev_sharpe_excess=1.32, dev_t_excess=3.15)
    table = pd.DataFrame([
        dict(row, line="ridge_600", role="candidate", picked=True, survives=True),
        dict(row, line="hier_600", role="report only", picked=False, survives=False, sharpe_excess=-0.2, t_excess=-0.3),
        dict(row, line="always 1", role="yardstick", picked=False, survives=None, dev_acc=np.nan, dev_points=np.nan)])
    text = "\n".join(se.dev_against_sealed(table, 450, {"ridge_600": (True, True), "hier_600": (True, False)},
                                           n_dev=1441))
    n = f"{se.N_PLACEBOS:,}"
    assert "## Dev against sealed: does each pass survive?" in text
    assert (f"| ridge_600 (pick) | both | 52.06% / 52.00% | +0.39 / +0.30 | +1.32 / +1.60 | +3.15 / +2.10 | "
            f"990 of {n} | 0.10 | **yes** |") in text
    assert "| hier_600 (report only) | 12 Dec only |" in text and "| +1.32 / -0.20 | +3.15 / -0.30 |" in text
    assert "| always 1 | - | - / 52.00% | - / +0.30 |" in text and text.count("| no |") == 1
    assert "Survive: 1 of 2 model lines (ridge_600)." in text
    assert "a t of 2 needs an excess Sharpe of about 1.50" in text and "over dev's 1,441 it took about 0.84" in text
    dry = "\n".join(se.dev_against_sealed(table, 450, dry=True))
    assert "## Dev against stand-in" in dry and "| ridge_600 (pick) | - |" in dry and "dev's" not in dry
    assert "the sealed ones are the test" in text and "means nothing" in dry and "are the test" not in dry


def test_the_whole_run_on_made_up_rows():
    rows, Xt = big_world()
    with tempfile.TemporaryDirectory() as tmp:
        sub_path = os.path.join(tmp, "sub.csv")
        table, pick = se.run(rows, Xt, tmp, sub_path, checks=False, log=None)
        t = table.set_index("line")
        assert list(table["line"]) == list(se.LINES)
        assert t.loc["sign(RET_1)", "points"] == 0 and t.loc["sign(RET_1)", "sharpe_excess"] == 0
        assert np.isclose(t.loc["always 1", "corr_always1"], 1.0)
        for c in se.CANDIDATES:                                    # the drift is found: down days called up
            assert t.loc[c, "sharpe_excess"] > 1 and t.loc[c, "points_g1"] > 3, (c, t.loc[c].to_dict())
        assert pick == se.pick_of(t.to_dict("index")) and pick in se.CANDIDATES
        assert int(t["picked"].sum()) == 1 and t.loc[pick, "picked"]
        assert list(table["role"]) == [se.role_of(k) for k in se.LINES]
        rep = t.loc[list(se.REPORTED)]                             # report only: graded, never picked
        assert not rep["picked"].any() and not rep["qualifies"].any() and (rep["sharpe_excess"] > 0).all()
        assert [bool(v) for v in rep["survives"]] == [bool(a > 0 and b < 0.5) for a, b in
                                                       zip(rep["sharpe_excess"], rep["corr_always1"])]
        assert t.loc[list(se.YARDSTICKS), "survives"].isna().all()
        saved = pd.read_csv(os.path.join(tmp, "sealed_lines.csv"))
        assert {"dev_acc", "dev_points", "dev_sharpe_excess", "dev_t_excess"} <= set(saved.columns)
        daily = pd.read_csv(os.path.join(tmp, "sealed_daily.csv"))
        assert daily["time"].min() == 2036 and daily["time"].max() == 2485 and len(daily) == 450
        assert list(daily.columns[3:]) == list(se.LINES)
        members = pd.read_csv(os.path.join(tmp, "sealed_members.csv"))
        assert len(members) and members["decision"].min() >= 1923 and members["decision"].max() <= 2469
        grid_lines = pd.read_csv(os.path.join(tmp, "sealed_grid_series.csv"))
        assert set(grid_lines["decision"]) == set(se.book_decisions(md.Config(first=se.FIRST, last_slot=se.LAST_SLOT)))
        fits = pd.read_csv(os.path.join(tmp, "sealed_fits.csv"))
        assert len(fits) == 22 * len(se.walk_tries(se.MODEL_LINES)) and (fits["called_rows"] > 0).all()
        sub = pd.read_csv(sub_path)
        assert list(sub["ROW_ID"]) == list(Xt["ROW_ID"]) and set(sub["prediction"]) <= {0, 1}
        tc = pd.read_csv(os.path.join(tmp, "sealed_test_calls.csv"))
        down1 = (tc["GROUP"] == 1) & (tc["s"] < 0)
        assert down1.any() and tc.loc[down1, "prediction"].mean() > 0.8
        with open(os.path.join(tmp, se.REPORT), encoding="utf-8") as f:
            rep = f.read()
        assert f"The pick: {pick}" in rep and "Dry run" not in rep
        assert "## Dev against sealed: does each pass survive?" in rep and f"| {pick} (pick) | - | - / " in rep
        assert all(f"| {k} (report only) |" in rep for k in se.REPORTED)


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
        print(f"ok  {name}")
    print(f"{len(tests)} checks passed")
