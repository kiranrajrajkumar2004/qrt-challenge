"""Today's move as a forecast of tomorrow's direction, by size in percent (Kiran, 9 Dec): the move itself, the
move relative to its group's average, and how much of the move was the group's. Dev rows only, from day 0
(time 0-2015); the embargo and the sealed block are never read. Exploratory: it picks nothing.

    python ret1_moves.py      -> results/ret1_moves_*.csv and results/ret1_moves_report.md   (seconds)

Reading the tables:
- "Same direction" is sign(RET_1)'s call being right, as the challenge scores it: after an up move, tomorrow
  up (target > 0); after a down move, tomorrow not up.
- The coin-flip line is what a call would score if today's move told nothing: the group's share of up days
  (50.8% over dev) after an up call, the share of not-up days after a down call. Lift = the share right minus
  that line; t is over dates (each date's lift on the cell's rows; t = mean / sd x sqrt(dates)). |t| of 2 or
  more reads as not a coin flip. A negative lift means betting against the call would have won.
- Moves are RET_1 in percent (RET_1 = 0.01 is 1%). Dev has no row with RET_1 of 0 or missing.

1. Today's move by size: < 0.1, 0.1-0.25, 0.25-0.5, 0.5-1, 1-2, 2-5 and 5% or more; after up moves, after
   down moves, and both.
2. The relative move: today's move minus its group's average move that day (the average includes the row, as
   feature 15 does). By its size (< 0.05, 0.05-0.1, 0.1-0.25, 0.25-0.5, 0.5-1, 1-2 and 2% or more): does
   tomorrow go the way of the relative move? After beating the group: tomorrow up; after lagging it: tomorrow
   not up. Rows where the relative move is exactly 0 are left out.
3. How much of today's move was the group's: r = group average / today's move.
   - against its group: r <= 0 (the group went the other way, or did not move);
   - more than its group: 0 < r < 0.8 (the same way as the group, further);
   - with its group: 0.8 <= r <= 1.25;
   - less than its group: r > 1.25 (the same way as the group, less far).
   By size of today's move: the share where tomorrow goes the same direction as today's move.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

import ret1_edge as e1
import scoring as sc

ABS = ((0.0, "< 0.1%"), (0.001, "0.1-0.25%"), (0.0025, "0.25-0.5%"), (0.005, "0.5-1%"), (0.01, "1-2%"),
       (0.02, "2-5%"), (0.05, "5% or more"))
REL = ((0.0, "< 0.05%"), (0.0005, "0.05-0.1%"), (0.001, "0.1-0.25%"), (0.0025, "0.25-0.5%"), (0.005, "0.5-1%"),
       (0.01, "1-2%"), (0.02, "2% or more"))
WITH = (0.8, 1.25)
CATS = ("against its group", "more than its group", "with its group", "less than its group")
GROUP_NAMES = [str(g) for g in e1.GROUPS] + ["all"]


def bucket(x, edges):
    """Index of the size bucket of |x| (edges are lower bounds, the first 0); -1 where x is missing."""
    lows = np.array([e for e, _ in edges[1:]])
    out = np.searchsorted(lows, np.abs(x), side="right")
    return np.where(np.isfinite(x), out, -1)


def cell(dev, right, expected, mask):
    """Share right, the coin-flip line, the lift and its t over dates, on the rows in mask."""
    m = np.asarray(mask, dtype=bool)
    if not m.any():
        return dict(rows=0, dates=0, same=np.nan, line=np.nan, lift=np.nan, t=np.nan)
    _, d = e1.per_date(dev, right - expected, m)
    return dict(rows=int(m.sum()), dates=int(len(d)), same=float(right[m].mean()), line=float(expected[m].mean()),
                lift=float((right - expected)[m].mean()), t=e1.tstat(d))


def gmask(dev, g):
    return np.ones(len(dev.group), dtype=bool) if g == "all" else dev.group == int(g)


def size_table(dev, value, calls, edges, up_name, down_name, base_up, keep):
    """Cells by group, size of `value` and side (value up, value down, both). `calls` are the 0/1 calls whose
    rightness is measured; `keep` the rows taken."""
    right = (calls == dev.y).astype(float)
    expected = np.where(calls == 1, base_up, 1 - base_up)
    b = bucket(value, edges)
    up, down = value > 0, value < 0
    rows = []
    for g in GROUP_NAMES:
        gm = gmask(dev, g) & keep
        for i, (_, label) in enumerate(edges):
            mb = gm & (b == i)
            for side, sm in ((up_name, up), (down_name, down), ("both", np.ones_like(up))):
                c = cell(dev, right, expected, mb & sm)
                rows.append(dict(group=g, size=label, side=side, share_of_rows=c["rows"] / gm.sum(), **c))
    return pd.DataFrame(rows)


def together_table(dev, R):
    """How closely each group moves together: each allocation's daily correlation with the rest of its group
    (the group's average move without it, over the allocation's dev dates), the typical size of a move and of
    the group's average move, and how often a strategy moved against its group or with it."""
    cell_sum = pd.Series(R.r1).groupby(R.cell).transform("sum").to_numpy()
    cell_n = pd.Series(R.r1).groupby(R.cell).transform("count").to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        loo = np.where(cell_n > 1, (cell_sum - R.r1) / (cell_n - 1), np.nan)
        r = R.gm / R.r1
    df = pd.DataFrame(dict(alloc=dev.X["ALLOCATION"].to_numpy(), group=dev.group, r1=R.r1, loo=loo)).dropna()
    corr = df.groupby(["group", "alloc"])[["r1", "loo"]].apply(
        lambda d: d["r1"].corr(d["loo"]) if len(d) > 30 else np.nan)
    rows = []
    for g in GROUP_NAMES:
        m = gmask(dev, g)
        c = (corr if g == "all" else corr.loc[int(g)]).dropna()
        cells = pd.DataFrame(dict(cell=R.cell[m], gm=R.gm[m])).drop_duplicates("cell")["gm"].abs()
        rows.append(dict(group=g, allocations=int(len(c)), corr_median=float(c.median()),
                         corr_q25=float(c.quantile(0.25)), corr_q75=float(c.quantile(0.75)),
                         move_median=float(np.median(np.abs(R.r1[m]))), group_move_median=float(cells.median()),
                         group_move_p90=float(cells.quantile(0.9)), group_days_over_half_pct=float((cells >= 0.005).mean()),
                         group_days_over_1pct=float((cells >= 0.01).mean()), group_move_max=float(cells.max()),
                         against_share=float(((r <= 0) & m).sum() / m.sum()),
                         with_share=float(((r >= WITH[0]) & (r <= WITH[1]) & m).sum() / m.sum())))
    return pd.DataFrame(rows)


def mix_table(dev, R, base_up):
    """Cells by group, how much of today's move was the group's, and size of today's move."""
    with np.errstate(divide="ignore", invalid="ignore"):
        r = R.gm / R.r1
    cat = np.select([r <= 0, r < WITH[0], r <= WITH[1], r > WITH[1]], [0, 1, 2, 3], default=-1)
    right = R.right.astype(float)
    expected = np.where(R.call == 1, base_up, 1 - base_up)
    b = bucket(R.r1, ABS)
    rows = []
    for g in GROUP_NAMES:
        gm = gmask(dev, g)
        for k, name in enumerate(CATS):
            mk = gm & (cat == k)
            c = cell(dev, right, expected, mk)
            rows.append(dict(group=g, mix=name, size="all sizes", share_of_rows=c["rows"] / gm.sum(), **c))
            for i, (_, label) in enumerate(ABS):
                c = cell(dev, right, expected, mk & (b == i))
                rows.append(dict(group=g, mix=name, size=label, share_of_rows=c["rows"] / gm.sum(), **c))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the report

def pct(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:.1f}"


def pts(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:+.1f}"


def tt(x):
    return "-" if x is None or not np.isfinite(x) else f"{x:.1f}"


def num(x):
    return "-" if x is None or not np.isfinite(x) else f"{int(x):,}"


def wide_sides(df, g, edges, up_name, down_name, up_head, down_head):
    """One line per size: share of rows, and per side the share right with its lift and t."""
    d = df[df["group"] == g]
    head = ["size", "rows", "share of rows %", f"{up_head} %", "lift", "t", f"{down_head} %", "lift", "t",
            "both: lift", "t"]
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for _, label in edges:
        x = d[d["size"] == label].set_index("side")
        u, w, a = x.loc[up_name], x.loc[down_name], x.loc["both"]
        lines.append("| " + " | ".join([label, num(a["rows"]), pct(a["share_of_rows"]), pct(u["same"]), pts(u["lift"]),
                                        tt(u["t"]), pct(w["same"]), pts(w["lift"]), tt(w["t"]), pts(a["lift"]),
                                        tt(a["t"])]) + " |")
    return "\n".join(lines)


def wide_mix(df, g):
    """One line per size of today's move; per mix, the share going the same way tomorrow, lift and t."""
    d = df[df["group"] == g]
    head = ["today's move"] + [h for name in CATS for h in (f"{name}: rows", "same way %", "lift", "t")]
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for label in ["all sizes"] + [lab for _, lab in ABS]:
        x = d[d["size"] == label].set_index("mix")
        cells = [label]
        for name in CATS:
            c = x.loc[name]
            cells += [num(c["rows"]), pct(c["same"]), pts(c["lift"]), tt(c["t"])]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def report(moves, rel, mix, base, together):
    L = ["# Today's move and tomorrow's direction, by size in percent", "",
         "Dev rows only, from day 0 (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing. "
         "Made by `python ret1_moves.py`; the method is in its docstring.", "",
         "- Coin-flip lines (the share of up days tomorrow): " + "; ".join(
             f"group {g} {100 * b:.1f}%" for g, b in base.items()) + ". After a down call the line is 100% minus "
         "that. Lift is in points above the line; t is over dates; |t| below 2 reads as a coin flip.", ""]
    head = ["group", "allocations", "correlation with the rest of the group: median", "25th-75th percentile",
            "median move %", "median group-average move %", "90th percentile group-average move %",
            "group days with an average move of 0.5% or more %", "of 1% or more %", "largest group-average move %",
            "rows moving against the group %", "rows moving with the group %"]
    L += ["## 0. How closely each group moves together", "",
          "Correlation: each allocation's daily move against the average move of the rest of its group, over its dev "
          "dates (median and middle half over the group's allocations). Against: the group's average went the other "
          "way. With: the group's average was within 0.8x-1.25x of the move.", "",
          "| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for r in together.to_dict("records"):
        L.append("| " + " | ".join([r["group"], num(r["allocations"]), f"{r['corr_median']:.2f}",
                                    f"{r['corr_q25']:.2f} to {r['corr_q75']:.2f}", f"{100 * r['move_median']:.2f}",
                                    f"{100 * r['group_move_median']:.2f}", f"{100 * r['group_move_p90']:.2f}",
                                    pct(r["group_days_over_half_pct"]), pct(r["group_days_over_1pct"]),
                                    f"{100 * r['group_move_max']:.2f}", pct(r["against_share"]),
                                    pct(r["with_share"])]) + " |")
    L += [""]
    L += ["## 1. Today's move: does tomorrow go the same way?", ""]
    for g in GROUP_NAMES:
        L += [f"**{'All groups' if g == 'all' else 'Group ' + g}**", "",
              wide_sides(moves, g, ABS, "up", "down", "after an up move: tomorrow up",
                         "after a down move: tomorrow not up"), ""]
    L += ["## 2. Today's move relative to its group's average: does tomorrow follow the relative move?", "",
          "Relative move = today's move minus the group's average move that day.", ""]
    for g in GROUP_NAMES:
        L += [f"**{'All groups' if g == 'all' else 'Group ' + g}**", "",
              wide_sides(rel, g, REL, "beat the group", "lagged the group", "beat the group: tomorrow up",
                         "lagged the group: tomorrow not up"), ""]
    L += ["## 3. How much of today's move was the group's", "",
          "r = the group's average move / today's move. Against its group: r <= 0. More than its group: "
          "0 < r < 0.8. With its group: 0.8 <= r <= 1.25. Less than its group: r > 1.25. Each cell: the share of "
          "rows where tomorrow goes the same way as today's move (below the line: betting against it would have "
          "won).", ""]
    for g in GROUP_NAMES:
        L += [f"**{'All groups' if g == 'all' else 'Group ' + g}**", "", wide_mix(mix, g), ""]
    L += ["Files: results/ret1_moves_today.csv, ret1_moves_relative.csv, ret1_moves_mix.csv, ret1_moves_together.csv."]
    return "\n".join(L) + "\n"


def main():
    dev = sc.load_dev()
    R = e1.Rows(dev)
    base = {g: float(dev.y[dev.group == g].mean()) for g in e1.GROUPS}
    base_up = np.vectorize(base.get)(dev.group).astype(float)
    every = np.ones(R.n, dtype=bool)
    moves = size_table(dev, R.r1, R.call, ABS, "up", "down", base_up, every & np.isfinite(R.r1) & (R.r1 != 0))
    own = R.r1 - R.gm
    own_calls = np.where(own < 0, 0, 1).astype(np.int8)
    rel = size_table(dev, own, own_calls, REL, "beat the group", "lagged the group", base_up,
                     np.isfinite(own) & (own != 0))
    mix = mix_table(dev, R, base_up)
    together = together_table(dev, R)
    os.makedirs(e1.OUT, exist_ok=True)
    moves.to_csv(e1.out("ret1_moves_today.csv"), index=False)
    rel.to_csv(e1.out("ret1_moves_relative.csv"), index=False)
    mix.to_csv(e1.out("ret1_moves_mix.csv"), index=False)
    together.to_csv(e1.out("ret1_moves_together.csv"), index=False)
    with open(e1.out("ret1_moves_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(moves, rel, mix, base, together))
    print(together.to_string(index=False))
    print("wrote results/ret1_moves_report.md")


if __name__ == "__main__":
    main()
