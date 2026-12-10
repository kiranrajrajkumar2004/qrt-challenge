"""Where sign(RET_1)'s edge comes from in each group, and whether the size of today's return changes how
well it predicts tomorrow (Kiran, 9 Dec). Also the data's day counts, which set the restart's periods.

Dev rows only, from the first day: time 0-2015. The embargo and the sealed block are never read (rule 2);
from them only date counts in qrt_date_order.csv are used. Exploratory: it informs which features to
build and picks nothing.

    python ret1_edge.py        -> results/ret1_edge_*.csv and results/ret1_edge_report.md   (about 1 min)

Conventions, as in scoring.py:
- sign(RET_1) calls 1 when RET_1 > 0 and 0 when RET_1 < 0. A RET_1 of 0 or missing calls 1 (V1's rule);
  those rows are counted but left out of the size tables.
- A row is right when its call equals (target > 0). t is clustered by date: each date's accuracy on the
  rows in question gives a daily P&L of 2 x (accuracy - 0.5), and t = mean / sd x sqrt(dates).
- Base rate: the share of the group's dev rows with target > 0 (for 1 calls), or not > 0 (for 0 calls).
  Lift = accuracy minus that base rate; its t is over dates (each date's accuracy minus the base rate).
- Thirds of dev, for stability: time 0-671, 672-1343, 1344-2015.

Parts of today's move:
- group: the mean RET_1 of the row's group on the same TS (feature 1). Its sign calls every row of the
  group alike that day.
- own: RET_1 minus that group mean (feature 15).

Size, three ways, each within a group:
- raw: |RET_1|, cut into deciles over the group's dev rows. A ruler from dev: fine for looking, not
  allowed in a feature (rule 1).
- scaled: |RET_1| over the standard deviation of the row's own RET_1..RET_20 (at least 10 of them).
  Allowed in a feature.
- the day test: within each (TS, GROUP) cell with at least 4 sized rows, the rows above the cell's
  middle rank of size against the rest. Each date's difference (top half's accuracy minus bottom half's)
  is averaged over dates, with its t. Allowed in a feature, and free of the day's direction.
- the group's move: |group mean RET_1|, one value per (TS, GROUP), in deciles over the group's dates.
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd
from scipy import stats as sst

import scoring as sc

OUT = os.path.join(sc.HERE, "results")
THIRDS = ((0, 671), (672, 1343), (1344, 2015))
RET = [f"RET_{k}" for k in range(1, 21)]
MIN_VOL_DAYS = 10
MIN_CELL = 4
N_BINS = 10
GROUPS = (1, 2, 3, 4)


def out(name):
    return os.path.join(OUT, name)


# ---------------------------------------------------------------- date-clustered statistics

def per_date(dev, values, mask):
    """Mean of `values` over the rows in mask, date by date: (date positions, means)."""
    m = np.asarray(mask, dtype=bool)
    d = dev.date[m]
    n = np.bincount(d, minlength=len(dev.dates))
    s = np.bincount(d, weights=np.asarray(values, dtype=float)[m], minlength=len(dev.dates))
    keep = np.flatnonzero(n > 0)
    return keep, s[keep] / n[keep]


def tstat(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 3:
        return np.nan
    sd = x.std(ddof=1)
    return float(x.mean() / sd * np.sqrt(len(x))) if sd > 0 else np.nan


def score(dev, right, mask):
    """Accuracy of the rows in mask, the t of its daily P&L, the annualised Sharpe, and always 1 on the
    same rows (accuracy and the t of the difference)."""
    m = np.asarray(mask, dtype=bool)
    if not m.any():
        return dict(rows=0, dates=0, accuracy=np.nan, always1=np.nan, sharpe=np.nan, t=np.nan, t_vs_always1=np.nan)
    _, acc = per_date(dev, right, m)
    _, one = per_date(dev, dev.y, m)
    pnl, pnl1 = 2 * (acc - 0.5), 2 * (one - 0.5)
    return dict(rows=int(m.sum()), dates=int(len(acc)), accuracy=float(np.mean(right[m])),
                always1=float(np.mean(dev.y[m])), sharpe=float(sc.stats(pnl)["sharpe"]), t=tstat(pnl),
                t_vs_always1=tstat(pnl - pnl1))


# ---------------------------------------------------------------- the row quantities

class Rows:
    """Per-row calls, parts of the move and sizes."""

    def __init__(self, dev):
        X = dev.X
        self.n = len(X)
        r1 = X["RET_1"].to_numpy(dtype=float)
        self.r1 = r1
        self.up, self.down = r1 > 0, r1 < 0
        self.flat = ~(self.up | self.down)                     # 0 or missing: V1 calls 1
        self.call = np.where(self.down, 0, 1).astype(np.int8)
        self.right = (self.call == dev.y).astype(np.int8)
        self.cell = dev.date.astype(np.int64) * 10 + dev.group
        gm = pd.Series(r1).groupby(self.cell).transform("mean").to_numpy()
        self.gm = gm
        own = r1 - gm
        self.right_g = (np.where(gm < 0, 0, 1) == dev.y).astype(np.int8)
        self.right_o = (np.where(own < 0, 0, 1) == dev.y).astype(np.int8)
        sg, sgm = np.sign(r1), np.sign(gm)
        both = np.isfinite(r1) & np.isfinite(gm) & (sg != 0) & (sgm != 0)
        self.agree, self.disagree = both & (sg == sgm), both & (sg != sgm)
        R = X[RET]
        vol = R.std(axis=1, ddof=1).to_numpy()
        cnt = R.notna().sum(axis=1).to_numpy()
        self.raw = np.where(self.up | self.down, np.abs(r1), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.scaled = np.where((cnt >= MIN_VOL_DAYS) & (vol > 0), self.raw / vol, np.nan)
        t = X["time"].to_numpy()
        self.third = np.full(self.n, -1)
        for i, (a, b) in enumerate(THIRDS):
            self.third[(t >= a) & (t <= b)] = i


def group_masks(dev):
    return [(str(g), dev.group == g) for g in GROUPS] + [("all", np.ones(len(dev.group), dtype=bool))]


# ---------------------------------------------------------------- tables

def days_tables(dev):
    order = pd.read_csv(os.path.join(sc.HERE, "qrt_date_order.csv"))
    blocks = []
    for b in ("dev", "embargo", "sealed"):
        g = order[order["block"] == b]
        blocks.append(dict(part=b, dates=len(g), time_slots=int(g["time"].nunique()), time_from=int(g["time"].min()),
                           time_to=int(g["time"].max()), dates_with_4_groups=int((g["groups"] == 4).sum())))
    test = pd.read_csv(glob.glob(os.path.join(sc.HERE, "X_test*.csv"))[0], usecols=["TS", "GROUP"])
    per_ts = test.groupby("TS")["GROUP"].nunique()
    blocks.append(dict(part="test", dates=int(len(per_ts)), time_slots=None, time_from=None, time_to=None,
                       dates_with_4_groups=int((per_ts == 4).sum())))
    X = dev.X
    tt = X["time"]
    groups = []
    for g in GROUPS:
        m = X["GROUP"] == g
        t = tt[m]
        groups.append(dict(group=g, time_from=int(t.min()), time_to=int(t.max()), dates=int(X.loc[m, "TS"].nunique()),
                           rows=int(m.sum()), allocations=int(X.loc[m, "ALLOCATION"].nunique()),
                           rows_per_date=float(m.sum() / X.loc[m, "TS"].nunique()),
                           **{f"dates_third_{i + 1}": int(X.loc[m & tt.between(a, b), "TS"].nunique())
                              for i, (a, b) in enumerate(THIRDS)}))
    return pd.DataFrame(blocks), pd.DataFrame(groups)


def overall_tables(dev, R):
    over, sides, thirds = [], [], []
    for g, m in group_masks(dev):
        over.append(dict(group=g, **score(dev, R.right, m)))
        base1 = float(dev.y[m].mean())
        for side, sm, base in (("1 calls (RET_1 > 0)", R.up, base1), ("0 calls (RET_1 < 0)", R.down, 1 - base1),
                               ("RET_1 = 0 or missing (calls 1)", R.flat, base1)):
            mm = m & sm
            if not mm.any():
                continue
            _, acc = per_date(dev, R.right, mm)
            sides.append(dict(group=g, side=side, rows=int(mm.sum()), share=float(mm.sum() / m.sum()),
                              accuracy=float(R.right[mm].mean()), base=base,
                              lift=float(R.right[mm].mean() - base), t_lift=tstat(acc - base)))
        for i in range(len(THIRDS)):
            s = score(dev, R.right, m & (R.third == i))
            thirds.append(dict(group=g, third=i + 1, **s))
    return pd.DataFrame(over), pd.DataFrame(sides), pd.DataFrame(thirds)


def component_table(dev, R):
    rows = []
    for g, m in group_masks(dev):
        for name, right, mm in (("sign(RET_1)", R.right, m),
                                ("sign(group mean RET_1): the group's move", R.right_g, m),
                                ("sign(RET_1 - group mean): the own move", R.right_o, m),
                                ("sign(RET_1) where own and group agree", R.right, m & R.agree),
                                ("sign(RET_1) where they disagree (it follows the own move)", R.right, m & R.disagree)):
            rows.append(dict(group=g, call=name, share_of_rows=float(mm.sum() / m.sum()), **score(dev, right, mm)))
    return pd.DataFrame(rows)


def size_tables(dev, R):
    """Deciles of raw and scaled size per group (and the within-group deciles pooled), plus the
    row-level Spearman correlation of size with being right."""
    dec, corr = [], []
    for measure, v in (("raw |RET_1|", R.raw), ("scaled |RET_1| / own 20-day sd", R.scaled)):
        bins = np.full(R.n, -1)
        for g in GROUPS:
            m = (dev.group == g) & np.isfinite(v)
            bins[np.flatnonzero(m)] = pd.qcut(v[m], N_BINS, labels=False, duplicates="drop")
        for g, gmask in group_masks(dev):
            m = gmask & np.isfinite(v)
            rho, p = sst.spearmanr(v[m], R.right[m])
            corr.append(dict(measure=measure, group=g, rows=int(m.sum()), spearman=float(rho), p=float(p)))
            for b in range(N_BINS):
                mb = m & (bins == b)
                if not mb.any():
                    continue
                dec.append(dict(measure=measure, group=g, decile=b + 1, size_median=float(np.median(v[mb])),
                                size_lo=float(v[mb].min()), size_hi=float(v[mb].max()),
                                up_share=float(R.up[mb].mean()), **score(dev, R.right, mb)))
    return pd.DataFrame(dec), pd.DataFrame(corr)


def day_split(dev, R, v, mask):
    """Within each (TS, GROUP) cell: accuracy of the rows above the cell's middle size rank minus the
    rest. One value per cell; returns a DataFrame of cells (date, group, time, diff)."""
    ok = np.asarray(mask, dtype=bool) & np.isfinite(v)
    idx = np.flatnonzero(ok)
    c = R.cell[idx]
    pct = pd.Series(v[idx]).groupby(c).rank(pct=True).to_numpy()
    size = pd.Series(c).map(pd.Series(c).value_counts()).to_numpy()
    use = size >= MIN_CELL
    idx, c, top = idx[use], c[use], pct[use] > 0.5
    df = pd.DataFrame(dict(cell=c, top=top, right=R.right[idx]))
    acc = df.groupby(["cell", "top"])["right"].mean().unstack()
    acc = acc.dropna()
    diff = (acc[True] - acc[False]).rename("diff").reset_index()
    diff["date"] = (diff["cell"] // 10).astype(int)
    diff["group"] = (diff["cell"] % 10).astype(int)
    diff["time"] = dev.dates["time"].to_numpy()[diff["date"].to_numpy()]
    return diff


def day_tests(dev, R):
    rows = []
    for measure, v in (("raw |RET_1|", R.raw), ("scaled |RET_1| / own 20-day sd", R.scaled)):
        cells = day_split(dev, R, v, np.ones(R.n, dtype=bool))
        for part, (a, b) in [("all dev", (0, 2015))] + [(f"third {i + 1}", ab) for i, ab in enumerate(THIRDS)]:
            cp = cells[(cells["time"] >= a) & (cells["time"] <= b)]
            for g in [str(x) for x in GROUPS] + ["all"]:
                x = cp if g == "all" else cp[cp["group"] == int(g)]
                if g == "all":
                    x = x.groupby("date")["diff"].mean()     # one value per date: the mean over its groups
                else:
                    x = x["diff"]
                rows.append(dict(measure=measure, period=part, group=g, dates=int(len(x)),
                                 top_minus_bottom=float(x.mean()) if len(x) else np.nan, t=tstat(x)))
    return pd.DataFrame(rows)


def group_move_table(dev, R):
    """Deciles of the group's move size |group mean RET_1|, one value per (TS, GROUP) cell."""
    df = pd.DataFrame(dict(cell=R.cell, group=dev.group, date=dev.date, gm=R.gm, right_g=R.right_g, right=R.right))
    cells = df.groupby("cell").agg(group=("group", "first"), date=("date", "first"), gm=("gm", "first"),
                                   acc_g=("right_g", "mean"), acc=("right", "mean"), rows=("right", "size"))
    cells = cells[np.isfinite(cells["gm"]) & (cells["gm"] != 0)]
    cells["size"] = cells["gm"].abs()
    out_rows, corr = [], []
    for g in GROUPS:
        c = cells[cells["group"] == g].copy()
        c["decile"] = pd.qcut(c["size"], N_BINS, labels=False, duplicates="drop") + 1
        rho, p = sst.spearmanr(c["size"], c["acc_g"])
        corr.append(dict(group=g, cells=int(len(c)), spearman=float(rho), p=float(p)))
        for d, x in c.groupby("decile"):
            out_rows.append(dict(group=g, decile=int(d), dates=int(len(x)), size_median=float(x["size"].median()),
                                 accuracy_group_sign=float(np.average(x["acc_g"], weights=x["rows"])),
                                 t_group_sign=tstat(2 * (x["acc_g"] - 0.5)),
                                 accuracy_sign_ret1=float(np.average(x["acc"], weights=x["rows"])),
                                 t_sign_ret1=tstat(2 * (x["acc"] - 0.5))))
    return pd.DataFrame(out_rows), pd.DataFrame(corr)


# ---------------------------------------------------------------- the report

def pct(x):
    return "-" if not np.isfinite(x) else f"{100 * x:.2f}"


def num(x, d=2):
    return "-" if x is None or not np.isfinite(x) else f"{x:.{d}f}"


def bps(x):
    return "-" if not np.isfinite(x) else f"{1e4 * x:.1f}"


def md(df, cols):
    """cols: (column, header, formatter)."""
    lines = ["| " + " | ".join(h for _, h, _ in cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r in df.to_dict("records"):                      # keeps each column's type (iterrows turns ints to floats)
        lines.append("| " + " | ".join(f(r[c]) for c, _, f in cols) + " |")
    return "\n".join(lines)


def report(blocks, groups, over, sides, thirds, comp, dec, corr, day, gmove, gcorr):
    s = str
    i = lambda x: f"{int(x):,}" if x is not None and np.isfinite(x) else "-"      # noqa: E731
    L = ["# Where sign(RET_1)'s edge comes from, and whether today's size matters", "",
         "Dev rows only, from the first day (time 0-2015). The sealed block stays closed: from it, only date "
         "counts. Exploratory: it informs which features to build and picks nothing. Made by "
         "`python ret1_edge.py`; the method is in its docstring.", ""]
    L += ["## How many days of data", "", md(blocks, [("part", "part", s), ("dates", "dates", i),
          ("time_slots", "time slots", i), ("time_from", "from time", i), ("time_to", "to time", i),
          ("dates_with_4_groups", "dates with all 4 groups", i)]), "",
          "- A time slot is one step of the rebuilt order (about one trading day). 36 slots hold two dates "
          "a day apart; the test dates sit outside the order.", "",
          "**Dev by group**", "", md(groups, [("group", "group", s), ("time_from", "from time", i),
          ("time_to", "to time", i), ("dates", "dates", i), ("rows", "rows", i), ("allocations", "allocations", i),
          ("rows_per_date", "rows per date", lambda x: num(x, 1)), ("dates_third_1", "dates, third 1", i),
          ("dates_third_2", "dates, third 2", i), ("dates_third_3", "dates, third 3", i)]), ""]
    sc_cols = [("rows", "rows", i), ("dates", "dates", i), ("accuracy", "accuracy %", pct),
               ("always1", "always 1 %", pct), ("sharpe", "Sharpe", num), ("t", "t", num),
               ("t_vs_always1", "t vs always 1", num)]
    L += ["## sign(RET_1) by group", "", md(over, [("group", "group", s)] + sc_cols), "",
          "**1 calls and 0 calls against their base rate**", "",
          md(sides, [("group", "group", s), ("side", "side", s), ("rows", "rows", i), ("share", "share %", pct),
                     ("accuracy", "accuracy %", pct), ("base", "base rate %", pct), ("lift", "lift, points", pct),
                     ("t_lift", "t", num)]), "",
          "**By third of dev** (time 0-671, 672-1343, 1344-2015)", "",
          md(thirds, [("group", "group", s), ("third", "third", s)] + sc_cols), ""]
    L += ["## The group's move against the own move", "",
          md(comp, [("group", "group", s), ("call", "call", s), ("share_of_rows", "share of rows %", pct)] + sc_cols),
          "", "- The group's move and the own move add up to RET_1. Where they disagree, sign(RET_1) follows "
          "whichever is larger.", ""]
    L += ["## Does the size of today's move matter?", "",
          "**The day test: within each (TS, GROUP), the larger half of today's moves against the smaller half**", "",
          md(day, [("measure", "size", s), ("period", "period", s), ("group", "group", s), ("dates", "dates", i),
                   ("top_minus_bottom", "accuracy, top half minus bottom half, points", pct), ("t", "t", num)]), "",
          "**Correlation of size with being right (row level, Spearman)**", "",
          md(corr, [("measure", "size", s), ("group", "group", s), ("rows", "rows", i),
                    ("spearman", "Spearman", lambda x: num(x, 4)), ("p", "p (rows treated as independent)",
                                                                       lambda x: f"{x:.1e}")]), "",
          "- The p-value treats rows as independent, which they are not (rows on one date move together); "
          "the day test's t is the one to read.", ""]
    for measure in dec["measure"].unique():
        d = dec[dec["measure"] == measure]
        fmt = bps if measure.startswith("raw") else num
        unit = "bps" if measure.startswith("raw") else "x own sd"
        L += [f"**Deciles of {measure}** (1 = smallest)", "",
              md(d, [("group", "group", s), ("decile", "decile", s), ("size_median", f"median size, {unit}", fmt),
                     ("up_share", "share of 1 calls %", pct)] + sc_cols), ""]
    L += ["## The size of the group's move", "",
          "Deciles of |group mean RET_1|, one value per (TS, GROUP). Accuracy of the group's sign as a call, and "
          "of sign(RET_1), on those cells.", "",
          md(gmove, [("group", "group", s), ("decile", "decile", s), ("dates", "dates", i),
                     ("size_median", "median size, bps", bps),
                     ("accuracy_group_sign", "group sign accuracy %", pct), ("t_group_sign", "t", num),
                     ("accuracy_sign_ret1", "sign(RET_1) accuracy %", pct), ("t_sign_ret1", "t", num)]), "",
          md(gcorr, [("group", "group", s), ("cells", "dates", i), ("spearman", "Spearman of size with the "
                                                                    "group sign's accuracy", lambda x: num(x, 3)),
                     ("p", "p", lambda x: f"{x:.1e}")]), ""]
    L += ["Files: results/ret1_edge_days.csv, ret1_edge_groups.csv, ret1_edge_sides.csv, ret1_edge_thirds.csv, "
          "ret1_edge_components.csv, ret1_edge_size_deciles.csv, ret1_edge_size_corr.csv, ret1_edge_day_test.csv, "
          "ret1_edge_group_move.csv."]
    return "\n".join(L) + "\n"


def main():
    dev = sc.load_dev()
    R = Rows(dev)
    blocks, groups = days_tables(dev)
    over, sides, thirds = overall_tables(dev, R)
    comp = component_table(dev, R)
    dec, corr = size_tables(dev, R)
    day = day_tests(dev, R)
    gmove, gcorr = group_move_table(dev, R)
    os.makedirs(OUT, exist_ok=True)
    pd.concat([blocks.assign(table="parts"), groups.assign(table="dev by group")]).to_csv(out("ret1_edge_days.csv"),
                                                                                          index=False)
    over.to_csv(out("ret1_edge_groups.csv"), index=False)
    sides.to_csv(out("ret1_edge_sides.csv"), index=False)
    thirds.to_csv(out("ret1_edge_thirds.csv"), index=False)
    comp.to_csv(out("ret1_edge_components.csv"), index=False)
    dec.to_csv(out("ret1_edge_size_deciles.csv"), index=False)
    corr.to_csv(out("ret1_edge_size_corr.csv"), index=False)
    day.to_csv(out("ret1_edge_day_test.csv"), index=False)
    pd.concat([gmove, gcorr.assign(table="spearman")]).to_csv(out("ret1_edge_group_move.csv"), index=False)
    with open(out("ret1_edge_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(blocks, groups, over, sides, thirds, comp, dec, corr, day, gmove, gcorr))
    print(over.to_string(index=False))
    print(day[day["period"] == "all dev"].to_string(index=False))
    print("wrote results/ret1_edge_report.md")


if __name__ == "__main__":
    main()
