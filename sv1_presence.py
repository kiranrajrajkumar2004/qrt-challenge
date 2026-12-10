"""10 Dec, exploratory, all dev days from day 0: rows where SIGNED_VOLUME_1 is reported against rows where it is
missing (about 74%). Found while checking the pairs screen's random copies: on dev, a momentum feature's tail
edge is far larger where SIGNED_VOLUME_1 is reported. Not part of the restart's fixed list; nothing here is a
decision.

    python sv1_presence.py   -> results/sv1_presence_calls.csv, results/sv1_presence_edges.csv,
                                results/sv1_presence_report.md

Dev rows only (time 0-2015); the sealed block stays closed. X_test is read for its dates' share of rows with
SIGNED_VOLUME_1 only (it has no targets).
- Report days: on about one date in five, every row has SIGNED_VOLUME_1; on the other dates about 9% do (a few
  allocations that always report). A report day is a date where more than half its rows have it, which a row can
  see from the other rows on its own TS (rule 1).
- Sides: report days (every row); other days, rows with SIGNED_VOLUME_1; other days, rows without.
- Calls: accuracy of sign(RET_1) and of always 1 on each side, by third of dev and by group, with the share of
  rows and the mean size of RET_1 and of the target.
- Edges: tail edges (screen.py's buckets, within each side) of a few features that pass the singles screen.
- Dates: the gaps between report days in the rebuilt time order, and the report days among the test dates.
"""
import glob
import os

import numpy as np
import pandas as pd

import features as ft
import scoring as sc
import screen as scr

OUT = scr.OUT
FEATURES = ("f23", "f13z_k10", "f15", "f09_k20", "f10_k20", "f33", "f01", "f08_k1")


def acc_row(name, m, y, r1, target):
    n = int(m.sum())
    if n == 0:
        return dict(slice=name, rows=0)
    call = (r1[m] > 0).astype(int)
    return dict(slice=name, rows=n, sign_ret1=float((call == y[m]).mean()), always_1=float(y[m].mean()),
                mean_abs_ret1_pct=float(100 * np.abs(r1[m]).mean()), mean_abs_target_pct=float(100 * np.abs(target[m]).mean()))


def main():
    dev = sc.load_dev()
    X = dev.X
    y, target, group = dev.y.astype(int), dev.target, dev.group
    r1 = X["RET_1"].to_numpy(dtype=float)
    sv = X["SIGNED_VOLUME_1"].notna().to_numpy()
    slot = X["time"].to_numpy()
    third = np.full(len(X), -1)
    for i, (a, b) in enumerate(scr.THIRDS):
        third[(slot >= a) & (slot <= b)] = i
    date_share = pd.Series(sv).groupby(dev.date).transform("mean").to_numpy()
    report_day = date_share > 0.5
    sides = (("report day", report_day), ("other day, reported", ~report_day & sv),
             ("other day, missing", ~report_day & ~sv))

    calls = []
    for side, m in sides:
        calls.append(dict(acc_row("all dev", m, y, r1, target), side=side))
        for i in range(3):
            calls.append(dict(acc_row(f"third {i + 1}", m & (third == i), y, r1, target), side=side))
        for g in scr.GROUPS:
            calls.append(dict(acc_row(f"group {g}", m & (group == g), y, r1, target), side=side))
            calls.append(dict(acc_row(f"group {g}, third 3", m & (group == g) & (third == 2), y, r1, target), side=side))
    calls = pd.DataFrame(calls)
    calls["share_of_rows"] = calls["rows"] / calls.groupby("slice")["rows"].transform("sum")

    F, _ = ft.compute_all(X)
    edges = []
    for f in FEATURES:
        v = F[f].to_numpy(dtype=float)
        for side, m in sides:
            for part, pm in [("all dev", np.ones(len(X), bool))] + [(f"third {i + 1}", third == i) for i in range(3)]:
                w = np.where(m & pm, v, np.nan)
                b, _ = scr.set_buckets(w, {"all": np.isfinite(w)})
                t = scr.tails(b["all"], y.astype(float), np.isfinite(w))
                edges.append(dict(feature=f, side=side, part=part, rows=int(np.isfinite(w).sum()),
                                  edge=np.nan if t is None else t[2] - t[3]))
    edges = pd.DataFrame(edges)

    per_date = pd.Series(sv).groupby(dev.date).mean()
    q = per_date.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
    other = ~report_day
    a = pd.factorize(X["ALLOCATION"])[0]
    per_alloc = pd.Series(sv[other]).groupby(a[other]).mean()                 # on other days
    always = int((per_alloc > 0.5).sum())
    rd_time = np.sort(dev.dates["time"].to_numpy()[per_date.index[per_date > 0.5]])
    gaps = pd.Series(np.diff(rd_time)).value_counts()
    xt = pd.read_csv(glob.glob(os.path.join(sc.HERE, "X_test*.csv"))[0], usecols=["TS", "SIGNED_VOLUME_1"])
    test_share = xt.assign(sv=xt["SIGNED_VOLUME_1"].notna()).groupby("TS")["sv"].mean()

    os.makedirs(OUT, exist_ok=True)
    calls.to_csv(os.path.join(OUT, "sv1_presence_calls.csv"), index=False)
    edges.to_csv(os.path.join(OUT, "sv1_presence_edges.csv"), index=False)
    pc = lambda x: "-" if not np.isfinite(x) else f"{100 * x:.2f}%"
    L = ["# Report days: SIGNED_VOLUME_1 reported or missing (all dev, from day 0; exploratory)", "",
         "Made by `python sv1_presence.py`. Dev rows only; the sealed block stays closed. Not part of the restart's "
         "fixed list: nothing here is a decision.", "",
         "## Calls on each side", "",
         "| slice | side | rows | share | sign(RET_1) | always 1 | gap | mean abs RET_1 | mean abs target |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in calls.to_dict("records"):
        if r["rows"] == 0:
            continue
        L.append(f"| {r['slice']} | {r['side']} | {r['rows']:,} | {100 * r['share_of_rows']:.0f}% | {pc(r['sign_ret1'])} | "
                 f"{pc(r['always_1'])} | {100 * (r['sign_ret1'] - r['always_1']):+.2f} | {r['mean_abs_ret1_pct']:.3f}% | "
                 f"{r['mean_abs_target_pct']:.3f}% |")
    L += ["", "## Tail edges on each side (points; buckets within the side)", "",
          "| feature | side | all dev | third 1 | third 2 | third 3 |", "| --- | --- | --- | --- | --- | --- |"]
    for (f, side), d in edges.groupby(["feature", "side"], sort=False):
        e = d.set_index("part")["edge"]
        L.append(f"| {f} | {side} | " + " | ".join(scr.pts(e.get(p, np.nan)) for p in
                                                   ("all dev", "third 1", "third 2", "third 3")) + " |")
    L += ["", "## Report days", "",
          f"- Report days (more than half a date's rows have SIGNED_VOLUME_1): {int((per_date > 0.5).sum())} of "
          f"{len(per_date)} dev dates ({100 * (per_date > 0.5).mean():.1f}%).",
          "- Share of rows with SIGNED_VOLUME_1 on a date, 5th / 25th / 50th / 75th / 95th percentile: "
          + " / ".join(f"{100 * x:.0f}%" for x in q.to_numpy()) + ".",
          f"- On other days, {always} allocations have it on more than half their rows (the ones that always report).",
          "- Gaps between report days in the rebuilt time order (slots: count): "
          + ", ".join(f"{int(k)}: {int(v)}" for k, v in gaps.sort_index().items()) + ". Mostly 5: one day a week.",
          f"- Test dates: {int((test_share > 0.5).sum())} of {len(test_share)} are report days.", ""]
    with open(os.path.join(OUT, "sv1_presence_report.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
