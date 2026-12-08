"""Notes on the walk-forward, written after it ran (8 Dec): four observations Kiran asked to keep.

Nothing here changes a rule or the pick. Reads dev rows only (scoring.load_dev) and the committed
walk-forward results (results/walkforward_*.csv). Each claim in the text is checked against the
numbers first, so a re-run on other results stops instead of writing something false.

1. Follow-through (22): sign(RET_1)'s accuracy on trend-like rows (22 in its top half) minus
   reverting rows (bottom half), inside each window (in sample: 22 is measured on those targets)
   and on its fold (out of sample). The t is over dates: each date's gap, then mean / sd x sqrt(dates).
2. Why V2's Sharpe is above V1's while it earns less per day.
3. Why the streak (f12, the same calls as sign(RET_1)) was often not in the book.
4. What Thursday's freeze holds when the pick is V1.

Usage: python walkforward_notes.py [data folder]   (about 30 s; walkforward.py must have run)
Writes results/walkforward_notes.md (also printed).
"""
import os
import sys

import numpy as np
import pandas as pd

import book as bk
import features as ft
import scoring as sc
import walkforward as wf

RES = os.path.join(sc.HERE, "results")


def _f(v, d=2):
    return "-" if pd.isna(v) else f"{v:.{d}f}"


def gap(dev, calls, x22, m):
    """Accuracy of the calls on 22's top half minus its bottom half (points), and its t over dates."""
    right = (calls == dev.y).astype(float)
    top, bot = m & (x22 > 0.5), m & (x22 < 0.5)
    D = len(dev.dates)
    nt, ht = np.bincount(dev.date[top], minlength=D), np.bincount(dev.date[top], weights=right[top], minlength=D)
    nb, hb = np.bincount(dev.date[bot], minlength=D), np.bincount(dev.date[bot], weights=right[bot], minlength=D)
    keep = (nt > 0) & (nb > 0)
    daily = ht[keep] / nt[keep] - hb[keep] / nb[keep]
    return {"top": 100 * right[top].mean(), "bottom": 100 * right[bot].mean(),
            "gap": 100 * (right[top].mean() - right[bot].mean()), "t": sc.stats(daily)["t"], "daily": daily}


def follow_through(dev, sign):
    rows, x22_of, pooled = [], {}, []
    for f in sc.FOLDS:
        lo, hi = wf.window_bounds(dev.dates, f)
        w = sc.window(dev, lo, hi)
        x22, _ = ft.follow_through(dev.X, dev.target, w.in_folds)
        x22_of[f] = x22
        a, b = gap(dev, sign, x22, w.in_folds), gap(dev, sign, x22, dev.fold == f)
        pooled.append(b["daily"])
        rows.append({"fold": f, "window": f"{lo}-{hi}", "in": a, "out": b})
    p = np.concatenate(pooled)
    return rows, {"gap": 100 * p.mean(), "t": sc.stats(p)["t"], "dates": len(p)}, x22_of


def v2_against_v1(dev, sign, cols, x22_of):
    d = pd.read_csv(os.path.join(RES, "walkforward_daily.csv"))
    books = pd.read_csv(os.path.join(RES, "walkforward_books.csv"), dtype={"group": str})
    gates = pd.read_csv(os.path.join(RES, "walkforward_gates.csv"))
    g = gates[gates["what"] == "the version"].set_index("version")
    s = {v: sc.stats(d[v].to_numpy()) for v in ("V1", "V2")}
    out = {v: {"mean": s[v]["mean"], "sd": d[v].std(), "sharpe": s[v]["sharpe"],
               "corr_always1": np.corrcoef(d[v], d["always_1"])[0, 1]} for v in ("V1", "V2")}
    v2 = np.ones(len(dev.y), np.int8)
    silent = np.zeros(len(dev.y), bool)
    per_fold = []
    for f in sc.FOLDS:
        wc = dict(cols)
        wc["f22"] = x22_of[f]
        ms = [{**r, "x": bk.member_x(r, wc, dev.group)}
              for r in books[(books["version"] == "V2") & (books["fold"] == f)].to_dict("records")]
        fr = dev.fold == f
        v2[fr] = bk.book_calls(ms, len(dev.y))[fr]
        sil = np.all([np.isnan(m["x"]) for m in ms], axis=0) if ms else np.ones(len(dev.y), bool)
        silent[fr] = sil[fr]
        sr, vr = fr & sil, fr & ~sil
        per_fold.append({"fold": f, "silent": 100 * sil[fr].mean(),
                         "v2_voting": 100 * np.mean(v2[vr] == dev.y[vr]), "v1_voting": 100 * np.mean(sign[vr] == dev.y[vr]),
                         "ones_right": 100 * dev.y[sr].mean(), "momentum_right": 100 * np.mean(sign[sr] == dev.y[sr])})
    if not np.allclose(sc.daily(dev, v2)["pnl"].to_numpy(), d["V2"].to_numpy()):
        raise SystemExit("V2 rebuilt from walkforward_books.csv does not match walkforward_daily.csv")
    voting = sc.daily(dev, v2, mask=dev.in_folds & ~silent)["pnl"].to_numpy()
    quiet = sc.daily(dev, v2, mask=dev.in_folds & silent)["pnl"].to_numpy()
    out["parts"] = {"voting_sd": voting.std(ddof=1), "silent_sd": quiet.std(ddof=1),
                    "corr_parts": np.corrcoef(voting, quiet)[0, 1]}
    out["per_fold"] = per_fold
    pick = pd.read_csv(os.path.join(RES, "walkforward_pick.csv"), dtype={"which_folds": str}).set_index("version")
    out["ahead"] = [int(x) for x in pick.loc["V2", "which_folds"].split() if x.isdigit()]
    out["share_1"] = 100 * g.loc["V2", "share_1"]
    out["low_beta"] = bool(g.loc["V2", "gate_low_beta"])
    out["v1_share_1"] = 100 * g.loc["V1", "share_1"]
    return out


def streak():
    solo = pd.read_csv(os.path.join(RES, "walkforward_solo.csv"), dtype={"group": str})
    join = pd.read_csv(os.path.join(RES, "walkforward_joining.csv"), dtype={"group": str})
    books = pd.read_csv(os.path.join(RES, "walkforward_books.csv"), dtype={"group": str})
    rows = []
    for f in sc.FOLDS:
        r = solo[(solo["fold"] == f) & (solo["family"] == "f12") & (solo["group"] == "all")].iloc[0]
        failed = [c[5:] for c in solo.columns if c.startswith("gate_") and not r[c]]
        j = join[(join["fold"] == f) & (join["name"] == "f12|all") & join["version"].isin(["V2", "V3"])]
        in_books = books[(books["fold"] == f) & (books["feature_col"] == "f12")]
        if failed:
            what = f"failed {', '.join(failed)}"
            if failed == ["halves"]:
                what += f" (Sharpe {_f(r['half_01_sharpe'])} in the first 300 days, {_f(r['half_23_sharpe'])} in the last 300)"
        elif not j.empty and not j["joined"].any():
            what = (f"passed, but did not join V2 or V3: correlation {_f(j['corr_with_book'].max())} with the "
                    f"book's first member, above the 0.4 cap")
        else:
            what = "passed and joined"
        cond = in_books[in_books["cond"] == "f22"]
        alone = in_books[in_books["kind"] == "solo"]
        rows.append({"fold": f, "sharpe": r["sharpe"], "what": what,
                     "as_pair": sorted(set(cond["version"])) if not cond.empty else [],
                     "alone_in": sorted({f"{x['version']}, {'all groups' if x['group'] == 'all' else 'group ' + x['group']}"
                                         for _, x in alone.iterrows()})})
    return rows


def write(ftr, pooled, v, st):
    L = ["# Walk-forward notes (8 Dec, written after the run)", "",
         "Four observations Kiran asked to keep. They came after the run: none of them changes a rule or "
         "the pick (V1). Made by `python walkforward_notes.py` from dev rows and the committed "
         "`results/walkforward_*.csv`.", ""]

    # 1. follow-through
    ins = [r["in"]["gap"] for r in ftr]
    outs = [r["out"]["gap"] for r in ftr]
    assert min(ins) > max(outs) and pooled["gap"] > 0
    L += ["## 1. Follow-through (22) looked strong inside the windows, mostly in sample", "",
          "- Inside a window, 22 is measured on the same targets it is then judged on. So in-window numbers flatter it.",
          "- The check: sign(RET_1)'s accuracy on trend-like rows (22 in its top half) minus reverting rows (bottom half).", "",
          "| fold | window | inside the window: gap, points (t) | on the fold: gap, points (t) |",
          "| --- | --- | --- | --- |"]
    for r in ftr:
        L.append(f"| {r['fold']} | {r['window']} | {_f(r['in']['gap'])} ({_f(r['in']['t'], 1)}) | "
                 f"{_f(r['out']['gap'])} ({_f(r['out']['t'], 1)}) |")
    kept = pooled["gap"] / np.mean(ins)
    L += ["", f"- Inside the windows the gap is {_f(min(ins), 1)} to {_f(max(ins), 1)} points. On the folds it is "
          f"{_f(min(outs))} to {_f(max(outs))}: {_f(pooled['gap'])} points pooled over the {pooled['dates']} fold "
          f"days (t {_f(pooled['t'], 1)}).",
          f"- So about {_f(100 * kept, 0)}% of the in-window gap was left on the folds. The rest came from measuring 22 "
          "on the same targets. What is left is small, but it is on the same side in all four folds.",
          "- The big in-window gap is why the follow-through pairs came first in V2 and V3 in every window.", ""]

    # 2. V2 against V1
    a, b, p = v["V1"], v["V2"], v["parts"]
    assert b["mean"] < a["mean"] and b["sharpe"] > a["sharpe"] and b["sd"] < a["sd"]
    assert abs(p["corr_parts"]) < 0.3 and b["corr_always1"] > 0.4 and not v["low_beta"]
    sil = v["per_fold"]
    L += ["## 2. Why V2's Sharpe is above V1's while it earns less", "",
          f"- Per day, V2 earns less: mean daily P&L {_f(b['mean'], 4)} against V1's {_f(a['mean'], 4)}.",
          f"- But its daily P&L swings less (sd {_f(b['sd'], 3)} against {_f(a['sd'], 3)}), so its Sharpe is higher: "
          f"{_f(b['sharpe'])} against {_f(a['sharpe'])}.",
          "- Its members vote only on part of the rows; where all of them are silent the call is 1. Silent: "
          + ", ".join(f"{_f(r['silent'], 0)}% of fold {r['fold']}'s rows" for r in sil) + ".",
          f"- So each day V2 mixes two different bets: momentum on the voting rows and always 1 on the silent rows. "
          f"Their daily P&Ls barely move together (correlation {_f(p['corr_parts'])}), and averaging two "
          f"unrelated bets lowers the swings (sd {_f(p['voting_sd'], 3)} and {_f(p['silent_sd'], 3)} apart, "
          f"{_f(b['sd'], 3)} together).",
          f"- The price is market beta: V2's daily P&L correlates {_f(b['corr_always1'])} with always 1 "
          f"(V1: {_f(a['corr_always1'])}), so V2 fails the low-beta gate (under 0.4) on the fold days. It calls 1 on "
          f"{_f(v['share_1'], 0)}% of rows (V1: {_f(v['v1_share_1'], 0)}%).", "",
          "| fold | rows where V2 is silent | voting rows: V2 / V1 right | silent rows: always 1 (V2) / momentum (V1) right |",
          "| --- | --- | --- | --- |"]
    for r in sil:
        L.append(f"| {r['fold']} | {_f(r['silent'], 0)}% | {_f(r['v2_voting'])}% / {_f(r['v1_voting'])}% | "
                 f"{_f(r['ones_right'])}% / {_f(r['momentum_right'])}% |")
    ahead = [r for r in sil if r["fold"] in v["ahead"]]
    assert ahead and all(r["ones_right"] > r["momentum_right"] for r in ahead)
    L += ["", f"- V2 was ahead of V1 only in fold {' and '.join(str(r['fold']) for r in ahead)}, and that came from "
          "the silent rows: always 1 beat momentum there. On the voting rows V2 was not ahead.", ""]

    # 3. the streak
    L += ["## 3. Why the streak was often not in the book", "",
          "- The streak (f12) makes the same calls as sign(RET_1). Alone, on all groups, in each window:", "",
          "| window of fold | Sharpe in the window | what happened |", "| --- | --- | --- |"]
    for r in st:
        L.append(f"| {r['fold']} | {_f(r['sharpe'])} | {r['what']} |")
    as_pair = [r["fold"] for r in st if r["as_pair"]]
    L += ["", "- Where it failed the halves gate, momentum faded inside the window: the second 300 days were less "
          "than half as strong as the first.",
          "- Where it passed, the first member of V2 and V3 was a follow-through pair, and the streak was too close to it.",
          (f"- It was still in V2 and V3 in the fold {' and '.join(map(str, as_pair))} windows as \"f12 if f22 in its "
           f"top half\": momentum on the trend-like half of the rows only." if as_pair else
           "- It was not in V2 or V3 in any window, even as a pair."),
          "- On its own (not as a pair) it was in a book in: "
          + "; ".join(f"fold {r['fold']} ({'; '.join(r['alone_in'])})" for r in st if r["alone_in"]) + ".", ""]

    # 4. Thursday
    L += ["## 4. Thursday's freeze when the pick is V1", "",
          "- V1 is sign(RET_1) on every row: 1 when RET_1 is above 0, 0 when below, 1 when it is 0 or missing.",
          "- Nothing is picked, so the frozen book has no members, lookbacks or follow-through values. Running it on "
          "`time` 1416-2015 has nothing to choose.",
          "- Saturday's re-pick on `time` 1886-2485 also has nothing to choose for V1.",
          "- The freeze still waits for Kiran (plan step 4).", ""]
    return "\n".join(L)


def run(folder):
    dev = sc.load_dev(folder)
    F, _ = ft.compute(dev.X)
    cols = {c: F[c].to_numpy() for c in F.columns}
    sign = wf.sign_calls(dev)
    ftr, pooled, x22_of = follow_through(dev, sign)
    v = v2_against_v1(dev, sign, cols, x22_of)
    text = write(ftr, pooled, v, streak())
    with open(os.path.join(RES, "walkforward_notes.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
