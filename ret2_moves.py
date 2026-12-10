"""Today's and yesterday's moves together (Kiran, 9 Dec): the 2-day move as a forecast of tomorrow's direction,
for the strategy itself and relative to its group, and the case where today went against yesterday ("up 4%
yesterday, down 0.5% today: a small step back, so up again tomorrow?"). Dev rows only, from day 0 (time
0-2015); the embargo and the sealed block are never read. Exploratory: it picks nothing.

    python ret2_moves.py      -> results/ret2_moves_*.csv and results/ret2_moves_report.md   (seconds)

Moves, from the row's own columns (RET_1 = today, RET_2 = yesterday; RET_1 = 0.01 is 1%). Dev has no missing
or zero value in RET_1 to RET_5.
- 2-day move: RET_1 + RET_2. For context, the 3-day and 5-day moves: RET_1 + ... + RET_k.
- Relative move on a day: the move minus its group's average move that day, over the rows of the same TS and
  GROUP, the row included (as feature 15 does). Yesterday's group average is the mean RET_2 of those rows.
  2-day relative move: today's relative move plus yesterday's.

Calls: 1 when the move is above 0, 0 when below; exactly 0 calls 1 (V1's rule). A call is right when it equals
(target > 0). The coin-flip line, lift and t are as in ret1_moves.py: the line is the group's share of up days
after a 1 call and of not-up days after a 0 call (within the period shown); t is over dates.

1. The calls side by side, by group and by third of dev (time 0-671, 672-1343, 1344-2015): accuracy, always 1,
   how often each call differs from today's (sign(RET_1)), how often it is right where it differs, and its
   accuracy minus today's with the t of that difference over dates.
2. The 2-day move by size in percent, and the 2-day relative move by size: does tomorrow go its way?
3. Today against yesterday. Rows where today's and yesterday's moves have opposite signs, by how much of
   yesterday's move today took back (|today| / |yesterday|: under 25%, 25-50%, 50-100%, 100-200%, 200% or more)
   and by yesterday's size. Each cell: the share of rows where tomorrow went yesterday's way, with the line,
   lift and t. Under 100% the 2-day move still points yesterday's way, so there the 2-day call and today's call
   disagree: a positive lift means the 2-day call wins, a negative one that today's call wins (the two lifts are
   exact opposites). Rows where both days went the same way are shown for comparison. The same for relative
   moves.
4. Yesterday at the same size of today's move: today's call (sign(RET_1)) by size of today's move, on rows
   where yesterday went the same way and where it went the other way, all dev and the last third. Separates
   yesterday's effect from today's size, which the table in 3 mixes in.
5. Today with part of yesterday taken away: sign(RET_1 - w x RET_2) for w = 1, 0.5 and 0.25 (and the same on
   relative moves), against today's call, by third. w = 1 is what a book would do with today as a momentum
   member and yesterday as a reversal member, both scaled by the same 20-day volatility; 0.5 and 0.25 are only
   there to see whether a lighter touch helps.

The report leaves out the share, lift and t of cells with fewer than 100 rows (they stay in the CSVs).
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

import ret1_edge as e1
import ret1_moves as m1
import scoring as sc

UNDO = ((0.0, "under 25%"), (0.25, "25-50%"), (0.5, "50-100%"), (1.0, "100-200%"), (2.0, "200% or more"))
YDAY = ((0.0, "< 0.1%"), (0.001, "0.1-0.25%"), (0.0025, "0.25-0.5%"), (0.005, "0.5-1%"), (0.01, "1% or more"))
PERIODS = (("all dev", (0, 2015)),) + tuple((f"third {i + 1}", ab) for i, ab in enumerate(e1.THIRDS))
GROUP_NAMES = m1.GROUP_NAMES
MIN_ROWS = 100
WEIGHTS = (1.0, 0.5, 0.25)
SAME = "went the same way as yesterday"
DIFFERS = "took back under 100% (the 2-day call differs from today's)"
REVERSED = "took back 100% or more"
CASES = (SAME,) + tuple(f"took back {lab}" for _, lab in UNDO) + (DIFFERS, REVERSED)


def calls_of(x):
    """1 when x >= 0, 0 when x < 0."""
    return np.where(x < 0, 0, 1).astype(np.int8)


class Moves:
    """Each row's moves over today, yesterday and the last k days, own and relative to its group."""

    def __init__(self, dev, R):
        X = dev.X

        def last(k):
            return X[[f"RET_{i}" for i in range(1, k + 1)]].to_numpy(dtype=float).sum(axis=1)

        self.today = R.r1
        self.yday = X["RET_2"].to_numpy(dtype=float)
        self.two, self.three, self.five = last(2), last(3), last(5)
        g2 = pd.Series(self.yday).groupby(R.cell).transform("mean").to_numpy()
        self.rel_today = R.r1 - R.gm
        self.rel_yday = self.yday - g2
        self.rel_two = self.rel_today + self.rel_yday

    def calls(self):
        return (("today: sign(RET_1)", self.today),
                ("yesterday alone: sign(RET_2)", self.yday),
                ("2-day: sign(RET_1 + RET_2)", self.two),
                ("3-day: sign(RET_1 + RET_2 + RET_3)", self.three),
                ("5-day: sign(RET_1 + ... + RET_5)", self.five),
                ("today vs group", self.rel_today),
                ("yesterday vs group, alone", self.rel_yday),
                ("2-day vs group", self.rel_two))

    def minus_calls(self):
        own = tuple((f"today - {w:g} x yesterday", self.today - w * self.yday) for w in WEIGHTS)
        rel = tuple((f"vs group: today - {w:g} x yesterday", self.rel_today - w * self.rel_yday) for w in WEIGHTS)
        return own + rel


def period_mask(dev, period):
    a, b = dict(PERIODS)[period]
    t = dev.X["time"].to_numpy()
    return (t >= a) & (t <= b)


def base_rates(dev):
    """Row-level share of up days of the row's group, per period: {period: array}."""
    out = {}
    for period, _ in PERIODS:
        pm = period_mask(dev, period)
        b = np.full(len(dev.group), np.nan)
        for g in e1.GROUPS:
            m = dev.group == g
            if (m & pm).any():
                b[m] = dev.y[m & pm].mean()
        out[period] = b
    return out


def calls_table(dev, M, calls):
    today_right = (calls_of(M.today) == dev.y).astype(float)
    rows = []
    for name, x in calls:
        c = calls_of(x)
        right = (c == dev.y).astype(float)
        differ = c != calls_of(M.today)
        for g in GROUP_NAMES:
            gm = m1.gmask(dev, g)
            for period, _ in PERIODS:
                m = gm & period_mask(dev, period)
                if not m.any():                          # group 1 has no rows in the first third
                    rows.append(dict(call=name, group=g, period=period, **e1.score(dev, right, m)))
                    continue
                _, d = e1.per_date(dev, right - today_right, m)
                md_ = m & differ
                rows.append(dict(call=name, group=g, period=period, **e1.score(dev, right, m),
                                 differs_share=float(md_.sum() / m.sum()),
                                 right_where_differs=float(right[md_].mean()) if md_.any() else np.nan,
                                 minus_today=float((right - today_right)[m].mean()),
                                 t_minus_today=e1.tstat(d) if md_.any() else np.nan))
    return pd.DataFrame(rows)


def against_table(dev, today, yday, base):
    """Cells by group, period, yesterday's size and how much of yesterday's move today took back: the share of
    rows where tomorrow went yesterday's way."""
    ok = np.isfinite(today) & np.isfinite(yday) & (today != 0) & (yday != 0)
    opp = ok & (np.sign(today) != np.sign(yday))
    same = ok & (np.sign(today) == np.sign(yday))
    ycall = calls_of(yday)
    right = (ycall == dev.y).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        undo = np.where(opp, np.abs(today) / np.abs(yday), np.nan)
    ub = m1.bucket(undo, UNDO)
    yb = m1.bucket(yday, YDAY)
    case_masks = ([same] + [opp & (ub == i) for i in range(len(UNDO))] + [opp & (undo < 1), opp & (undo >= 1)])
    rows = []
    for period, _ in PERIODS:
        expected = np.where(ycall == 1, base[period], 1 - base[period])
        pm = period_mask(dev, period)
        for g in GROUP_NAMES:
            gm = m1.gmask(dev, g) & pm & ok
            n = int(gm.sum())
            for yi, ylab in [(-1, "all sizes")] + list(enumerate(lab for _, lab in YDAY)):
                ym = gm if yi < 0 else gm & (yb == yi)
                for case, cm in zip(CASES, case_masks):
                    c = m1.cell(dev, right, expected, ym & cm)
                    rows.append(dict(group=g, period=period, yesterday=ylab, case=case,
                                     share_of_rows=c["rows"] / n if n else np.nan, **c))
    return pd.DataFrame(rows)


def same_size_table(dev, today, yday, edges, base):
    """Today's call by size of today's move, where yesterday went the same way and where it went the other way."""
    c = calls_of(today)
    right = (c == dev.y).astype(float)
    ok = np.isfinite(today) & np.isfinite(yday) & (today != 0) & (yday != 0)
    sides = (("yesterday the same way", ok & (np.sign(today) == np.sign(yday))),
             ("yesterday the other way", ok & (np.sign(today) != np.sign(yday))))
    b = m1.bucket(today, edges)
    rows = []
    for period in ("all dev", "third 3"):
        expected = np.where(c == 1, base[period], 1 - base[period])
        pm = period_mask(dev, period)
        for g in GROUP_NAMES:
            gm = m1.gmask(dev, g) & pm
            for i, (_, label) in enumerate([(None, "all sizes")] + list(edges)):
                bm = gm if i == 0 else gm & (b == i - 1)
                for side, sm in sides:
                    rows.append(dict(group=g, period=period, today=label, yesterday=side,
                                     **m1.cell(dev, right, expected, bm & sm)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the report

def f2(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:.2f}"


def p2(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:+.2f}"


def table(head, lines):
    return "\n".join(["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
                     + ["| " + " | ".join(cells) + " |" for cells in lines])


def calls_md(df, g, names):
    d = df[df["group"] == g]
    head = ["call", "differs from today's call: % of rows", "right where it differs %"]
    for period, _ in PERIODS:
        head += [f"{period}: accuracy %", "minus today's, points", "t"]
    lines = []
    for name in names:
        x = d[d["call"] == name].set_index("period")
        a = x.loc["all dev"]
        cells = [name, m1.pct(a["differs_share"]), m1.pct(a["right_where_differs"])]
        for period, _ in PERIODS:
            r = x.loc[period]
            cells += [f2(r["accuracy"]), p2(r["minus_today"]), m1.tt(r["t_minus_today"])]
        lines.append(cells)
    x = d[d["call"] == names[0]].set_index("period")
    lines.append(["always 1", "", ""] + [c for period, _ in PERIODS for c in (f2(x.loc[period, "always1"]), "", "")])
    return table(head, lines)


def enough(r, *values):
    """The cell's formatted values, or "-" for each when it has fewer than MIN_ROWS rows."""
    return list(values) if r["rows"] >= MIN_ROWS else ["-"] * len(values)


def against_md(df, g, period, sizes):
    d = df[(df["group"] == g) & (df["period"] == period)]
    head = ["yesterday's move", "today's move", "rows", "share of rows %", "tomorrow went yesterday's way %",
            "line %", "lift", "t"]
    lines = []
    for ylab in sizes:
        x = d[d["yesterday"] == ylab].set_index("case")
        for case in CASES:
            r = x.loc[case]
            lines.append([ylab, case, m1.num(r["rows"])] + enough(r, m1.pct(r["share_of_rows"]), m1.pct(r["same"]),
                                                                  m1.pct(r["line"]), m1.pts(r["lift"]), m1.tt(r["t"])))
    return table(head, lines)


def against_thirds_md(df, g):
    d = df[(df["group"] == g) & (df["yesterday"] == "all sizes")]
    head = ["today's move"] + [h for period, _ in PERIODS for h in (f"{period}: rows", "yesterday's way %", "lift", "t")]
    lines = []
    for case in CASES:
        cells = [case]
        for period, _ in PERIODS:
            r = d[(d["period"] == period) & (d["case"] == case)].iloc[0]
            cells += [m1.num(r["rows"])] + enough(r, m1.pct(r["same"]), m1.pts(r["lift"]), m1.tt(r["t"]))
        lines.append(cells)
    return table(head, lines)


def same_size_md(df, g, edges):
    d = df[df["group"] == g]
    sides = ("yesterday the same way", "yesterday the other way")
    head = ["today's move"] + [h for period in ("all dev", "third 3") for side in sides
                               for h in (f"{period}, {side}: rows", "today's way %", "lift", "t")]
    lines = []
    for label in ["all sizes"] + [lab for _, lab in edges]:
        cells = [label]
        for period in ("all dev", "third 3"):
            for side in sides:
                r = d[(d["period"] == period) & (d["today"] == label) & (d["yesterday"] == side)].iloc[0]
                cells += [m1.num(r["rows"])] + enough(r, m1.pct(r["same"]), m1.pts(r["lift"]), m1.tt(r["t"]))
        lines.append(cells)
    return table(head, lines)


def report(calls, two, rel_two, against, rel_against, same_size, rel_same_size, minus, base):
    names = list(calls["call"].unique())
    title = lambda g: f"**{'All groups' if g == 'all' else 'Group ' + g}**"      # noqa: E731
    sizes = ["all sizes"] + [lab for _, lab in YDAY]
    L = ["# Today and yesterday together: the 2-day move and tomorrow's direction", "",
         "Dev rows only, from day 0 (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing. "
         "Made by `python ret2_moves.py`; the method is in its docstring.", "",
         "- Coin-flip lines over all dev (the share of up days tomorrow): " + "; ".join(
             f"group {g} {100 * b:.1f}%" for g, b in base.items()) + ". After a down call the line is 100% minus "
         "that. Lift is in points above the line; t is over dates; |t| below 2 reads as a coin flip.", ""]
    L += ["## 1. The calls side by side", "",
          "Each call against today's call, sign(RET_1), on the same rows. Thirds: time 0-671, 672-1343, 1344-2015.",
          ""]
    for g in GROUP_NAMES:
        L += [title(g), "", calls_md(calls, g, names), ""]
    L += ["## 2. The 2-day move by size: does tomorrow go its way?", "",
          "2-day move = today's move + yesterday's (RET_1 + RET_2).", ""]
    for g in GROUP_NAMES:
        L += [title(g), "", m1.wide_sides(two, g, m1.ABS, "up", "down", "2 days up: tomorrow up",
                                          "2 days down: tomorrow not up"), ""]
    L += ["**The 2-day relative move** (today's and yesterday's moves, each minus its group's average that day)",
          ""]
    for g in GROUP_NAMES:
        L += [title(g), "", m1.wide_sides(rel_two, g, m1.REL, "beat the group", "lagged the group",
                                          "beat the group over 2 days: tomorrow up",
                                          "lagged it: tomorrow not up"), ""]
    for label, df in (("the strategy's own moves", against), ("moves relative to the group", rel_against)):
        L += [f"## 3. Today against yesterday: {label}", "",
              "Rows where today's move went the other way from yesterday's, by how much of yesterday's move today "
              "took back. Each cell: the share of rows where tomorrow went yesterday's way. Positive lift: the "
              "trend (yesterday, and the 2-day call where it differs) wins. Negative lift: today's call wins.", "",
              title("all") + ", all dev, by yesterday's size", "", against_md(df, "all", "all dev", sizes), "",
              title("all") + ", all sizes, by third", "", against_thirds_md(df, "all"), ""]
        for g in GROUP_NAMES[:-1]:
            L += [title(g) + ", all dev, all sizes", "", against_md(df, g, "all dev", ["all sizes"]), ""]
    for label, df, edges in (("the strategy's own moves", same_size, m1.ABS),
                             ("moves relative to the group", rel_same_size, m1.REL)):
        L += [f"## 4. Yesterday, at the same size of today's move: {label}", "",
              "Today's call, sign(RET_1) (or the sign of today's relative move), by size of today's move: on rows "
              "where yesterday went the same way, and where it went the other way. Each cell: the share of rows "
              "where tomorrow went today's way.", ""]
        for g in GROUP_NAMES:
            L += [title(g), "", same_size_md(df, g, edges), ""]
    mnames = list(minus["call"].unique())
    L += ["## 5. Today with part of yesterday taken away", "",
          "sign(today - w x yesterday) against today's call alone. w = 1 is a book with today as a momentum member "
          "and yesterday as a reversal member, both scaled by the same 20-day volatility.", ""]
    for g in GROUP_NAMES:
        L += [title(g), "", calls_md(minus, g, mnames), ""]
    L += ["Files: results/ret2_moves_calls.csv, ret2_moves_two_day.csv, ret2_moves_two_day_relative.csv, "
          "ret2_moves_against.csv, ret2_moves_against_relative.csv, ret2_moves_same_size.csv, "
          "ret2_moves_same_size_relative.csv, ret2_moves_minus.csv."]
    return "\n".join(L) + "\n"


def main():
    dev = sc.load_dev()
    R = e1.Rows(dev)
    M = Moves(dev, R)
    base_p = base_rates(dev)
    base = {g: float(dev.y[dev.group == g].mean()) for g in e1.GROUPS}
    calls = calls_table(dev, M, M.calls())
    two = m1.size_table(dev, M.two, calls_of(M.two), m1.ABS, "up", "down", base_p["all dev"], M.two != 0)
    rel_two = m1.size_table(dev, M.rel_two, calls_of(M.rel_two), m1.REL, "beat the group", "lagged the group",
                            base_p["all dev"], np.isfinite(M.rel_two) & (M.rel_two != 0))
    against = against_table(dev, M.today, M.yday, base_p)
    rel_against = against_table(dev, M.rel_today, M.rel_yday, base_p)
    same_size = same_size_table(dev, M.today, M.yday, m1.ABS, base_p)
    rel_same_size = same_size_table(dev, M.rel_today, M.rel_yday, m1.REL, base_p)
    minus = calls_table(dev, M, M.calls()[:1] + M.minus_calls())
    os.makedirs(e1.OUT, exist_ok=True)
    for name, df in (("calls", calls), ("two_day", two), ("two_day_relative", rel_two), ("against", against),
                     ("against_relative", rel_against), ("same_size", same_size),
                     ("same_size_relative", rel_same_size), ("minus", minus)):
        df.to_csv(e1.out(f"ret2_moves_{name}.csv"), index=False)
    with open(e1.out("ret2_moves_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(calls, two, rel_two, against, rel_against, same_size, rel_same_size, minus, base))
    cols = ["call", "period", "accuracy", "always1", "differs_share", "right_where_differs", "minus_today",
            "t_minus_today"]
    print(pd.concat([calls, minus[minus["call"] != calls["call"].iloc[0]]])
          .query("group == 'all'")[cols].to_string(index=False))
    print("wrote results/ret2_moves_report.md")


if __name__ == "__main__":
    main()
