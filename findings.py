"""8 Dec follow-ups on steps 2-4: what the draft book is made of, where its lead over sign(RET_1)
comes from, what the if-statements (conditions) do to momentum, why the group features are weak, and
how the test set is built.

Diagnostics only: nothing here is a candidate for the book, and no decision is taken here. Scores
use the four dev folds. The sealed block stays closed: section 9 reads only the TS, ALLOCATION and
GROUP columns of its rows (to count allocations), never its returns, signed volumes or targets.

Usage: python findings.py [data folder]   (reads the 7 Dec in-sample results of steps 2-4; kept for the record)
Writes results/findings_tables.md (also printed). The written summary is results/findings_8dec.md.
"""
import glob
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats as st

import book as bk
import features as ft
import pairs as pr
import scoring as sc

# The draft book of 7 Dec (results/book_draft_members.csv) and versions of it, by member name.
DRAFT = ["f04mm_k5|f06_k3|top|1", "f11_k20|f20|top|all", "f12|all", "f13z_k5|4", "f07|3"]
SIGN = "sign(RET_1) alone (1)"
VERSIONS = {
    "draft book (5)": DRAFT,
    "without the turnover pair (4)": ["f04mm_k5|f06_k3|top|1", "f12|all", "f13z_k5|4", "f07|3"],
    "without both sweep pairs (3)": ["f12|all", "f13z_k5|4", "f07|3"],
    "streak + other groups in group 3 (2)": ["f12|all", "f07|3"],
    SIGN: ["f12|all"],   # the streak calls exactly like sign(RET_1)
}
GROUPS = (1, 2, 3, 4)
GROUP_SETS = ("all", "1", "2", "3", "4")
# If-statements shown as a policy: momentum where the condition is in its top half, 1 elsewhere.
POLICIES = [("f14_k3", "all"), ("f14_k5", "all"), ("f14_k3", "4"), ("f14_k5", "4"),
            ("f06_k3", "1"), ("f06_k3", "2"), ("f20", "all"), ("f17", "1")]
# Step 2 families that read the group or the market, with the streak for reference.
GROUP_FAMILIES = ["f12", "f01", "f03a", "f02", "f03b", "f04pct", "f04z", "f04mm", "f07", "f08"]
GATES = ["gate_halves", "gate_direction", "gate_zero_calls_right", "gate_ones_beat_base",
         "gate_zeros_beat_base", "gate_low_beta", "gate_null"]
RESULTS = os.path.join(sc.HERE, "results")
# The 7 Dec sweep's conditioner columns (feature 22 came later, with the walk-forward).
OLD_COND_COLS = ("f05", "f06_k3", "f06_k5", "f06_k10", "f14_k3", "f14_k5", "f14_k10", "f17", "f20")


def old_candidates(dev, F):
    """The 7 Dec in-sample candidates from results/solo_picks.csv, pairs_written.csv and pairs_sweep.csv
    (book.py's loader before the walk-forward): name, x on its rows (NaN elsewhere), direction and
    the Sharpe it is ranked by."""
    out = []

    def rows_of(group):
        return np.ones(len(dev.y), bool) if str(group) == "all" else dev.group == int(group)

    solo = pd.read_csv(os.path.join(RESULTS, "solo_picks.csv"), dtype={"group": str})
    for _, r in solo[solo["passed"]].iterrows():
        x = np.where(rows_of(r["group"]), F[r["name"]].to_numpy(), np.nan)
        out.append({"name": f"{r['name']}|{r['group']}", "kind": "solo", "group": r["group"], "x": x,
                    "direction": r["direction"], "rank_sharpe": r["floor_sharpe"]})
    for file in ("pairs_written.csv", "pairs_sweep.csv"):
        t = pd.read_csv(os.path.join(RESULTS, file), dtype={"group": str})
        for _, r in t[t["joins"]].iterrows():
            rows = rows_of(r["group"])
            if r["half"] == "flip":
                x = pr.flipped(F[r["feature_col"]].to_numpy(), F[r["cond"]].to_numpy())
            else:
                rows = rows & pr.in_half(F[r["cond"]].to_numpy(), r["half"])
                x = F[r["feature_col"]].to_numpy()
            out.append({"name": f"{r['pair']}|{r['group']}", "kind": r["kind"], "group": r["group"],
                        "x": np.where(rows, x, np.nan), "direction": r["direction"], "rank_sharpe": r["sharpe"]})
    return sorted(out, key=lambda c: -c["rank_sharpe"])


# ---------------------------------------------------------------- helpers

def tstat(a):
    """t of a daily series against 0."""
    a = np.asarray(a, dtype=float)
    a = a[~np.isnan(a)]
    if len(a) < 2 or a.std(ddof=1) == 0:
        return np.nan
    return a.mean() / a.std(ddof=1) * np.sqrt(len(a))


def acc(dev, calls, mask=None):
    """Accuracy in % over the fold rows, optionally narrowed by a mask."""
    m = dev.in_folds if mask is None else dev.in_folds & mask
    return 100 * np.mean(np.asarray(calls)[m] == dev.y[m])


def in_set(dev, group):
    return np.ones(len(dev.y), bool) if str(group) == "all" else dev.group == int(group)


def table(df, digits=2):
    """A DataFrame as a markdown table."""
    def cell(v):
        if isinstance(v, (float, np.floating)):
            return "-" if np.isnan(v) else f"{v:.{digits}f}"
        return str(v)
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "| " + " | ".join("---" for _ in df.columns) + " |"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def turned(df, label):
    """Groups as columns: one row per measure."""
    out = df.set_index("group").T.reset_index().rename(columns={"index": label})
    out.columns = [label] + [f"group {g}" for g in out.columns[1:]]
    return out


# ---------------------------------------------------------------- 1. the book against sign(RET_1)

def versions(dev, cands):
    missing = [n for v in VERSIONS.values() for n in v if n not in cands]
    if missing:
        raise SystemExit(f"members not among the candidates (were steps 2-4 re-run?): {missing}")
    calls = {k: bk.book_daily(dev, [cands[n] for n in v])[0] for k, v in VERSIONS.items()}
    days = {k: sc.daily(dev, c) for k, c in calls.items()}
    base = days[SIGN]["pnl"].to_numpy()
    rows = []
    for k, d in days.items():
        pnl, a1 = d["pnl"].to_numpy(), d["always1"].to_numpy()
        s = sc.evaluate(dev, calls=calls[k])["summary"]
        r = {"version": k, "accuracy %": acc(dev, calls[k]), "Sharpe": sc.stats(pnl)["sharpe"], "t": tstat(pnl),
             "t vs always 1": tstat(pnl - a1), "t vs sign(RET_1)": np.nan if k == SIGN else tstat(pnl - base)}
        for f in sc.FOLDS:
            m = (d["fold"] == f).to_numpy()
            r[f"vs sign, fold {f}"] = np.nan if k == SIGN else tstat((pnl - base)[m])
        r["gates"] = f"{int(s['gates_passed'])}/{int(s['gates_total'])}"
        r["Sharpe folds 0-1 / 2-3"] = f"{s['half_01_sharpe']:.2f} / {s['half_23_sharpe']:.2f}"
        rows.append(r)
    a1 = days[SIGN]["always1"].to_numpy()
    rows.append({"version": "always 1", "accuracy %": acc(dev, np.ones(len(dev.y), np.int8)),
                 "Sharpe": sc.stats(a1)["sharpe"], "t": tstat(a1), "t vs always 1": np.nan,
                 "t vs sign(RET_1)": tstat(a1 - base), **{f"vs sign, fold {f}": np.nan for f in sc.FOLDS},
                 "gates": "-", "Sharpe folds 0-1 / 2-3": "-"})
    return calls, pd.DataFrame(rows)


# ---------------------------------------------------------------- 2. per group

def per_group(dev, calls):
    book, sign = calls["draft book (5)"], calls[SIGN]
    ones = np.ones(len(dev.y), np.int8)
    n_rows = dev.in_folds.sum()
    accs, gaps = [], []
    for g in GROUPS:
        m = dev.group == g
        for name, c in (("book", book), ("sign(RET_1)", sign), ("always 1", ones)):
            accs.append({"group": g, "calls": name, **{f"fold {f}": acc(dev, c, m & (dev.fold == f)) for f in sc.FOLDS},
                         "all": acc(dev, c, m)})
        db, ds = sc.daily(dev, book, mask=m), sc.daily(dev, sign, mask=m)

        def ahead(other):
            return sum(acc(dev, book, m & (dev.fold == f)) > acc(dev, other, m & (dev.fold == f)) for f in sc.FOLDS)

        right = lambda c: np.sum((np.asarray(c) == dev.y) & dev.in_folds & m)
        gaps.append({"group": g,
                     "book - always 1 (points)": acc(dev, book, m) - acc(dev, ones, m),
                     "t vs always 1": tstat(db["pnl"].to_numpy() - db["always1"].to_numpy()),
                     "folds ahead of always 1": ahead(ones),
                     "book - sign(RET_1) (points)": acc(dev, book, m) - acc(dev, sign, m),
                     "t vs sign(RET_1)": tstat(db["pnl"].to_numpy() - ds["pnl"].to_numpy()),
                     "folds ahead of sign(RET_1)": ahead(sign),
                     "points of the overall lead": 100 * (right(book) - right(sign)) / n_rows})
    return pd.DataFrame(accs), pd.DataFrame(gaps)


def group3_by_fold(dev, F, sign):
    ones = np.ones(len(dev.y), np.int8)
    f07 = sc.feature_calls(F["f07"].to_numpy(), sc.MOMENTUM)
    m = dev.group == 3
    return pd.DataFrame([{"calls (group 3 rows)": name, **{f"fold {f}": acc(dev, c, m & (dev.fold == f)) for f in sc.FOLDS},
                          "all": acc(dev, c, m)}
                         for name, c in (("sign(RET_1)", sign), ("always 1", ones), ("other groups today (f07)", f07))])


# ---------------------------------------------------------------- 3. who votes, who wins

def members(dev, cands):
    V = np.vstack([sc.vote(cands[n]["x"], cands[n]["direction"]) for n in DRAFT])
    book = sc.book_calls(V)
    side = np.sign(V)
    split = ((side > 0).sum(0) > 0) & ((side < 0).sum(0) > 0)
    streak = DRAFT.index("f12|all")
    streak_alone = (side[streak] != 0) & ((np.delete(side, streak, axis=0) != 0).sum(0) == 0)
    rows = []
    for g in GROUPS:
        m = dev.in_folds & (dev.group == g)
        r = {"group": g, "members voting, mean": (side[:, m] != 0).sum(0).mean(),
             "streak is the only voter %": 100 * np.mean(streak_alone[m]),
             "members split %": 100 * np.mean(split[m])}
        for i, n in enumerate(DRAFT):
            on = m & split & (side[i] != 0)
            r[f"{n}: votes %"] = 100 * np.mean((side[i] != 0)[m])
            r[f"{n}: wins splits %"] = 100 * np.mean((side[i][on] > 0).astype(int) == book[on]) if on.any() else np.nan
        rows.append(r)
    sizes = []
    for i, n in enumerate(DRAFT):
        on = dev.in_folds & ~np.isnan(cands[n]["x"])
        v = np.abs(V[i][on])
        sizes.append({"member": n, "reads on % of fold rows": 100 * on.sum() / dev.in_folds.sum(),
                      "median |vote|": np.median(v), "90th percentile |vote|": np.quantile(v, 0.9)})
    return turned(pd.DataFrame(rows), "per group"), pd.DataFrame(sizes)


# ---------------------------------------------------------------- 4. the sweep and its two joiners

def sweep():
    sw = pd.read_csv(os.path.join(RESULTS, "pairs_sweep.csv"), dtype={"group": str})
    counts = pd.DataFrame([{"group set": g, "tries": len(t), "beat the feature alone": int(t["beats_compare"].sum()),
                            "beat the best fake": int(t["beats_fakes"].sum()), "all 7 gates": int(t["all_gates"].sum()),
                            "join": int(t["joins"].sum())}
                           for g, t in sw.groupby("group")])
    cols = {"pair": "pair", "group": "group", "sharpe": "Sharpe", "compare_sharpe": "feature alone",
            "fake_p": "fake p", "best_fake_sharpe_95": "best fake, 95th pct", "active_share": "share of rows voted on",
            "accuracy": "accuracy", "base_1": "always 1 on those rows", "share_1": "share of 1 calls",
            "excess_t": "t vs always 1", "half_01_sharpe": "Sharpe folds 0-1", "half_23_sharpe": "Sharpe folds 2-3"}
    joins = sw.loc[sw["joins"], list(cols)].rename(columns=cols)
    return sw, counts, joins


# ---------------------------------------------------------------- 5. if-statements on sign(RET_1)

def conditions(dev, F, sw, sign):
    rows = []
    for gs in GROUP_SETS:
        gm = in_set(dev, gs)
        for cond in OLD_COND_COLS:
            v = F[cond].to_numpy()
            top, bottom = gm & pr.in_half(v, "top"), gm & pr.in_half(v, "bottom")
            a = sc.daily(dev, sign, mask=top)["pnl"].to_numpy()
            b = sc.daily(dev, sign, mask=bottom)["pnl"].to_numpy()
            s = sw[(sw["feature_col"] == "f12") & (sw["group"] == gs) & (sw["cond"] == cond)].set_index("half")
            rows.append({"group set": gs, "condition": cond, "top half, % of rows": 100 * np.mean(top[dev.in_folds & gm]),
                         "accuracy, top %": acc(dev, sign, top), "accuracy, bottom %": acc(dev, sign, bottom),
                         "gap (points)": acc(dev, sign, top) - acc(dev, sign, bottom),
                         "Welch t of the gap": st.ttest_ind(a, b, equal_var=False).statistic,
                         "folds with top > bottom": sum(acc(dev, sign, top & (dev.fold == f)) > acc(dev, sign, bottom & (dev.fold == f))
                                                        for f in sc.FOLDS),
                         "sweep fake p, top": s.loc["top", "fake_p"], "sweep fake p, bottom": s.loc["bottom", "fake_p"]})
    return pd.DataFrame(rows)


def policies(dev, F, sign):
    ones = np.ones(len(dev.y), np.int8)
    base = sc.daily(dev, sign)["pnl"].to_numpy()
    rows = []
    for cond, gs in POLICIES:
        gm = in_set(dev, gs)
        top = pr.in_half(F[cond].to_numpy(), "top")
        rest = gm & ~top
        calls = np.where(rest, ones, sign)
        rows.append({"condition": cond, "group set": gs, "top half, % of rows": 100 * np.mean(top[dev.in_folds & gm]),
                     "momentum on the top half %": acc(dev, sign, gm & top), "momentum on the rest %": acc(dev, sign, rest),
                     "always 1 on the rest %": acc(dev, ones, rest), "momentum everywhere %": acc(dev, sign, gm),
                     "momentum on top, 1 elsewhere %": acc(dev, calls, gm),
                     "t against momentum everywhere": tstat(sc.daily(dev, calls)["pnl"].to_numpy() - base)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 6. group features

def group_features():
    p = pd.read_csv(os.path.join(RESULTS, "solo_picks.csv"), dtype={"group": str})
    q = p[p["family"].isin(GROUP_FAMILIES)].copy()
    q["failed gates"] = q[GATES].apply(lambda r: ", ".join(g[5:] for g in GATES if not r[g]) or "-", axis=1)
    q["_set"] = q["group"].map({g: i for i, g in enumerate(GROUP_SETS)})
    q["_fam"] = q["family"].map({f: i for i, f in enumerate(GROUP_FAMILIES)})
    q = q.sort_values(["_set", "_fam"])
    q["accuracy %"] = 100 * q["accuracy"]
    cols = {"group": "group set", "name": "feature", "direction": "direction", "accuracy %": "accuracy %",
            "floor_sharpe": "floor Sharpe", "t": "t", "excess_t": "t vs always 1", "half_01_sharpe": "Sharpe folds 0-1",
            "half_23_sharpe": "Sharpe folds 2-3", "gates_passed": "gates passed", "failed gates": "failed gates"}
    return q[list(cols)].rename(columns=cols)


def carry_over(dev, F, sign):
    """Does today's group move say where most of the group goes tomorrow? Group-days with at least 5 rows."""
    fr = dev.in_folds
    d = pd.DataFrame({"date": dev.date[fr], "g": dev.group[fr], "fold": dev.fold[fr], "y": dev.y[fr],
                      "group_up": (F["f01"].to_numpy()[fr] > 0.5).astype(int),
                      "breadth_up": (F["f03a"].to_numpy()[fr] > 0.5).astype(int), "own_up": sign[fr]})
    cell = (d.groupby(["date", "g"]).agg(share_up=("y", "mean"), group_up=("group_up", "first"),
                                         breadth_up=("breadth_up", "first"), fold=("fold", "first"), n=("y", "size"))
            .reset_index())
    cell = cell[cell["n"] >= 5].copy()
    cell["most"] = np.select([cell["share_up"] > 0.5, cell["share_up"] < 0.5], [1, 0], -1)   # -1: an even split
    d = d.merge(cell[["date", "g", "most"]], on=["date", "g"])
    rows = []
    for g in GROUPS:
        c = cell[(cell["g"] == g) & (cell["most"] >= 0)]
        r = d[d["g"] == g]
        rows.append({"group": g, "group-days": len(c),
                     "group up today -> most of it up tomorrow %": 100 * np.mean(c["group_up"] == c["most"]),
                     **{f"  fold {f} %": 100 * np.mean(c.loc[c["fold"] == f, "group_up"] == c.loc[c["fold"] == f, "most"])
                        for f in sc.FOLDS},
                     "same with breadth (most rows up today) %": 100 * np.mean(c["breadth_up"] == c["most"]),
                     "rows that go with most of their group %": 100 * np.mean(np.where(r["most"] < 0, 0.5, r["y"] == r["most"])),
                     "row accuracy of the group call %": 100 * np.mean(r["group_up"] == r["y"]),
                     "own call agrees with the group call %": 100 * np.mean(r["own_up"] == r["group_up"])})
    return turned(pd.DataFrame(rows), "per group (fold rows)")


# ---------------------------------------------------------------- 9. the test set

def test_set(folder):
    cols = ["TS", "ALLOCATION", "GROUP"]
    tr = pd.read_csv(glob.glob(os.path.join(folder, "X_train*.csv"))[0], usecols=cols)
    te = pd.read_csv(glob.glob(os.path.join(folder, "X_test*.csv"))[0], usecols=cols)
    order = pd.read_csv(os.path.join(folder, "qrt_date_order.csv"))[["TS", "time", "block", "fold"]]
    tr = tr.merge(order, on="TS", how="left")
    tr["part"] = np.where(tr["block"] == "dev", np.where(tr["fold"] >= 0, "dev folds", "dev before the folds"), tr["block"])
    parts = [("train, all", tr)] + [(p, tr[tr["part"] == p]) for p in ("dev before the folds", "dev folds", "embargo", "sealed")]
    parts.append(("test", te))
    rows = []
    for name, d in parts:
        a = d.groupby("GROUP")["ALLOCATION"].nunique()
        s = d["GROUP"].value_counts(normalize=True)
        per_date = d.groupby("TS")["GROUP"].nunique()
        rows.append({"part": name, "dates": d["TS"].nunique(), "allocations": d["ALLOCATION"].nunique(),
                     **{f"group {g}: allocations (rows %)": f"{a.get(g, 0)} ({100 * s.get(g, 0):.0f}%)" for g in GROUPS},
                     "dates with all 4 groups": int((per_date == 4).sum())})
    g_tr = tr.groupby("ALLOCATION")["GROUP"].agg(["nunique", "first"])
    g_te = te.groupby("ALLOCATION")["GROUP"].first()
    both = g_te.index.intersection(g_tr.index)
    ids = {p: set(tr.loc[tr["part"] == p, "ALLOCATION"]) for p in ("dev folds", "sealed")}
    test_ids = set(g_te.index)
    late = set(tr.loc[tr["time"] >= tr.loc[tr["part"] == "dev folds", "time"].min(), "ALLOCATION"])
    odd = []
    for a in sorted(test_ids - late):
        d = tr[tr["ALLOCATION"] == a]
        odd.append(f"{a} (group {d['GROUP'].iloc[0]}): {len(d)} training dates (time {d['time'].min()}-{d['time'].max()}), "
                   f"{int((te['ALLOCATION'] == a).sum())} test dates")
    facts = [
        f"Training allocations ever in two groups: {int((g_tr['nunique'] > 1).sum())}.",
        f"Test allocations: {len(test_ids)}; also in training: {len(both)}; new: {len(test_ids) - len(both)}; "
        f"in a different group than in training: {int((g_te.loc[both] != g_tr.loc[both, 'first']).sum())}.",
        f"Test allocations seen in the dev folds: {len(test_ids & ids['dev folds'])}; in the sealed block: {len(test_ids & ids['sealed'])}.",
        f"Sealed-block allocations seen in the dev folds: {len(ids['sealed'] & ids['dev folds'])} of {len(ids['sealed'])}.",
        "Test allocations missing from the folds and everything after them: " + ("; ".join(odd) if odd else "none") + ".",
    ]
    return pd.DataFrame(rows), facts


# ---------------------------------------------------------------- report

def run(folder):
    t0 = time.time()
    dev = sc.load_dev(folder)
    F, _ = ft.compute(dev.X)
    cands = {c["name"]: c for c in old_candidates(dev, F)}
    calls, vt = versions(dev, cands)
    sign = calls[SIGN]
    accs, gaps = per_group(dev, calls)
    g3 = group3_by_fold(dev, F, sign)
    who, sizes = members(dev, cands)
    sw, counts, joins = sweep()
    cond = conditions(dev, F, sw, sign)
    pol = policies(dev, F, sign)
    gf = group_features()
    co = carry_over(dev, F, sign)
    ts_parts, ts_facts = test_set(folder)

    out = [
        "# 8 Dec findings: tables",
        "",
        "Made by `python findings.py`. Diagnostics only (no new book candidates); four dev folds, sealed block closed. "
        "The written summary is results/findings_8dec.md. Accuracy in %; t is a daily series against 0; "
        "\"t vs X\" is the daily P&L minus X's on the same dates.",
        f"Run time {time.time() - t0:.0f} s.",
        "",
        "## 1. Book versions against sign(RET_1) (all groups)",
        "",
        table(vt),
        "",
        "## 2. Per group",
        "",
        "Accuracy by fold:",
        "",
        table(accs),
        "",
        "The draft book against always 1 and sign(RET_1) in each group. \"Points of the overall lead\" splits the "
        "book's lead over sign(RET_1) (all fold rows) by group:",
        "",
        table(gaps),
        "",
        "Group 3, by fold:",
        "",
        table(g3),
        "",
        "## 3. The draft book: who votes and who wins",
        "",
        "\"Members split\": rows where at least one member says up and another says down. \"Wins splits\": on those rows, "
        "the share where the book's call goes the member's way.",
        "",
        table(who),
        "",
        "Vote sizes (fold rows where the member reads):",
        "",
        table(sizes, 3),
        "",
        "## 4. The step 3 sweep and its two joiners",
        "",
        table(counts),
        "",
        table(joins, 3),
        "",
        "## 5. If-statements on sign(RET_1)",
        "",
        "sign(RET_1) on the rows where each condition is in its top half against its bottom half (the step 3 sweep's "
        "tries; its fake p compares the half's Sharpe with the best of 360 fake conditions):",
        "",
        table(cond),
        "",
        "As a policy: momentum where the condition is in its top half, always 1 on the rest of that group set:",
        "",
        table(pol),
        "",
        "## 6. Group features",
        "",
        "Step 2 picks for the features that read the group or the market (streak f12 for reference):",
        "",
        table(gf),
        "",
        "Does today's group move say where most of the group goes tomorrow? Group mean of RET_1 above 0 against the "
        "majority of the group's targets the next day (group-days with at least 5 rows; even splits left out):",
        "",
        table(co, 1),
        "",
        "## 7. The test set",
        "",
        "Only the TS, ALLOCATION and GROUP columns (training, sealed block included, and test):",
        "",
        table(ts_parts),
        "",
    ] + [f"- {f}" for f in ts_facts] + [""]
    text = "\n".join(out)
    with open(os.path.join(RESULTS, "findings_tables.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
