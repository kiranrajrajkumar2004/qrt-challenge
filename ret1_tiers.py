"""Size tiers (Kiran, 9 Dec): sign(RET_1) is a coin flip on small moves and strong on big ones. Inside each tier
of today's move, can another feature do better? Two tests per tier. Dev rows only, from day 0 (time 0-2015);
the embargo and the sealed block are never read. Exploratory: it picks nothing, and anything that passes still
has to go through a walk-forward and the sealed block.

    python ret1_tiers.py      -> results/ret1_tiers_*.csv and results/ret1_tiers_report.md   (about a minute)

Tiers, by the size of today's move |RET_1| (fixed cut-offs, as Kiran asked; the 7 Dec rules ban them in a
feature, so using them needs Kiran's change): under 0.1%, 0.1-0.25%, 0.25-0.5%, 0.5% or more.

A. Replace the call. Inside a tier, call every row with a candidate feature instead of sign(RET_1): momentum
   (the candidate's sign; 0 calls 1) or reversal (the opposite). Compared with sign(RET_1) on the same rows:
   the difference in accuracy, and its t over dates (each date's mean difference). Where a candidate is
   missing, the row keeps sign(RET_1).
B. Flip part of a tier. A conditioner splits the tier in two. Where sign(RET_1) is right less than half the
   time, calling the opposite gains. Each half: sign(RET_1)'s accuracy and the t of its daily P&L
   (2 x (accuracy - 0.5) per date). A negative t means flipping that half gains.

Pass bars, written before the run:
- A: one direction beats sign(RET_1) on the tier in each third of dev (time 0-671, 672-1343, 1344-2015), with
  an all-dev t of 3 or more.
- B: sign(RET_1) is right less than half the time in that half in each third of dev, with an all-dev t of -3
  or less.
The bars are applied pooled over the four groups and per group (a group's thirds are those where it has rows).
The report gives the number of tries.

Candidates (A), each a number whose sign is the momentum call:
  own history
    yesterday              RET_2
    3-, 5-, 10-, 20-day    RET_1 + ... + RET_k
    biggest of 5 days      the largest of RET_1..RET_5 by size, with its sign
    last real move         the most recent RET_k (k = 1..20) at least as big as the median size of RET_1..RET_20
    today vs its usual     RET_1 minus the mean of RET_1..RET_20
    up days of 10          the count of RET_1..RET_10 above 0, minus 5
  the group and the market (rows on the same TS; group means include the row)
    group today            the group's mean RET_1
    group 5-day            the group's mean 5-day move
    other groups today     the mean RET_1 of the other groups' rows
    market 5-day           the mean 5-day move of every row
    group breadth          the share of the group with RET_1 above 0, minus 0.5
    today vs group         RET_1 minus the group's mean
  flow
    flow yesterday         SIGNED_VOLUME_2 minus the mean of SIGNED_VOLUME_2..20
    group flow             the group's mean of flow yesterday
    flow today             SIGNED_VOLUME_1 minus the mean of SIGNED_VOLUME_2..20 (26% of rows have it)
  plain
    always 1

Conditioners (B), each splitting a tier in two (rows where it is undefined are in neither half):
    group's way            the group's mean move went the same way as today's move / the other way
    other groups' way      the other groups' mean move went the same way / the other way
    yesterday's way        RET_2 went the same way / the other way
    5-day trend before     RET_2 + ... + RET_6 went the same way / the other way
    20-day trend before    RET_2 + ... + RET_20 went the same way / the other way
    flow yesterday         flow yesterday went the same way / the other way
    flow today             flow today went the same way / the other way
    2-sd day               |RET_1| at least 2 x the sd of RET_1..RET_20 / below
    streak of 3            RET_1, RET_2 and RET_3 all the same way / not
    wild strategy          the sd of RET_1..RET_20 above the group's median that day / not
    fast strategy          MEDIAN_DAILY_TURNOVER above the group's median that day / not
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

import ret1_edge as e1
import ret1_moves as m1
import ret2_moves as m2
import scoring as sc

TIERS = ((0.0, "under 0.1%"), (0.001, "0.1-0.25%"), (0.0025, "0.25-0.5%"), (0.005, "0.5% or more"))
PERIODS = m2.PERIODS
THIRD_NAMES = [p for p, _ in PERIODS[1:]]
GROUP_NAMES = m1.GROUP_NAMES
T_PASS = 3.0
RET = [f"RET_{k}" for k in range(1, 21)]
SV_PAST = [f"SIGNED_VOLUME_{k}" for k in range(2, 21)]


def by_cell(keys, x, how="mean"):
    return pd.Series(x).groupby(keys).transform(how).to_numpy()


def candidates(dev, R):
    X = dev.X
    r = X[RET].to_numpy(dtype=float)
    a = np.abs(r)
    rows = np.arange(len(r))

    def k_sum(k):
        return np.nansum(r[:, :k], axis=1)

    five = k_sum(5)
    big5 = r[rows, np.nanargmax(a[:, :5], axis=1)]
    real = a >= np.nanmedian(a, axis=1)[:, None]         # missing days compare False
    last_real = r[rows, np.argmax(real, axis=1)]
    ts_sum, ts_n = by_cell(dev.date, R.r1, "sum"), by_cell(dev.date, R.r1, "count")
    g_sum, g_n = by_cell(R.cell, R.r1, "sum"), by_cell(R.cell, R.r1, "count")
    with np.errstate(invalid="ignore", divide="ignore"):
        other = np.where(ts_n > g_n, (ts_sum - g_sum) / (ts_n - g_n), np.nan)
    sv_mean = np.nanmean(X[SV_PAST].to_numpy(dtype=float), axis=1)
    flow_y = X["SIGNED_VOLUME_2"].to_numpy(dtype=float) - sv_mean
    flow_t = X["SIGNED_VOLUME_1"].to_numpy(dtype=float) - sv_mean
    return {"yesterday": r[:, 1], "3-day": k_sum(3), "5-day": five, "10-day": k_sum(10), "20-day": k_sum(20),
            "biggest of 5 days": big5, "last real move": last_real,
            "today vs its usual": r[:, 0] - np.nanmean(r, axis=1),
            "up days of 10": (r[:, :10] > 0).sum(axis=1) - 5.0,
            "group today": R.gm, "group 5-day": by_cell(R.cell, five), "other groups today": other,
            "market 5-day": by_cell(dev.date, five),
            "group breadth": by_cell(R.cell, (R.r1 > 0).astype(float)) - 0.5,
            "today vs group": R.r1 - R.gm,
            "flow yesterday": flow_y, "group flow": by_cell(R.cell, flow_y), "flow today": flow_t,
            "always 1": np.ones(len(r))}


def conditioners(dev, R, C):
    """name -> (array: 1 first half, 0 second half, -1 neither; first half's name; second half's name)."""
    X = dev.X
    r = X[RET].to_numpy(dtype=float)
    s1 = np.sign(R.r1)

    def way(x):
        sx = np.sign(x)
        return np.where(np.isfinite(x) & (sx != 0), (sx == s1).astype(int), -1)

    def above_group_median(x):
        return np.where(np.isfinite(x), (x > by_cell(R.cell, x, "median")).astype(int), -1)

    vol = np.nanstd(r, axis=1, ddof=1)
    same, other = "the same way as today", "the other way"
    return {"group's way": (way(R.gm), same, other),
            "other groups' way": (way(C["other groups today"]), same, other),
            "yesterday's way": (way(r[:, 1]), same, other),
            "5-day trend before": (way(np.nansum(r[:, 1:6], axis=1)), same, other),
            "20-day trend before": (way(np.nansum(r[:, 1:20], axis=1)), same, other),
            "flow yesterday": (way(C["flow yesterday"]), same, other),
            "flow today": (way(C["flow today"]), same, other),
            "2-sd day": (np.where(vol > 0, (np.abs(R.r1) >= 2 * vol).astype(int), -1), "2 sd or more", "under 2 sd"),
            "streak of 3": (((np.sign(r[:, 1]) == s1) & (np.sign(r[:, 2]) == s1)).astype(int), "3 days the same way",
                            "not"),
            "wild strategy": (above_group_median(vol), "above the group's median volatility", "at or below"),
            "fast strategy": (above_group_median(X["MEDIAN_DAILY_TURNOVER"].to_numpy(dtype=float)),
                              "above the group's median turnover", "at or below")}


def masks(dev, R):
    """(group, tier label, period) -> row mask; and the tier index of each row."""
    tier = m1.bucket(R.r1, TIERS)
    pm = {p: m2.period_mask(dev, p) for p, _ in PERIODS}
    out = {}
    for g in GROUP_NAMES:
        gm = m1.gmask(dev, g)
        for i, (_, tl) in enumerate(TIERS):
            for p, _ in PERIODS:
                out[(g, tl, p)] = gm & (tier == i) & pm[p]
    return out, tier


def replace_table(dev, R, C, M):
    rt = R.right.astype(float)
    rows = []
    for name, x in C.items():
        ok = np.isfinite(x)
        mom = np.where(ok, m2.calls_of(np.where(ok, x, 0.0)), R.call)
        rev = np.where(ok, 1 - mom, R.call)
        for direction, call in (("momentum", mom), ("reversal", rev)):
            right = (call == dev.y).astype(float)
            diff, differs = right - rt, call != R.call
            for (g, tl, p), m in M.items():
                if not m.any():
                    continue
                _, d = e1.per_date(dev, diff, m)
                rows.append(dict(candidate=name, direction=direction, group=g, tier=tl, period=p, rows=int(m.sum()),
                                 dates=int(len(d)), accuracy=float(right[m].mean()), today=float(rt[m].mean()),
                                 always1=float(dev.y[m].mean()), differs=float(differs[m].mean()),
                                 diff=float(diff[m].mean()), t=e1.tstat(d)))
    return pd.DataFrame(rows)


def flip_table(dev, R, K, M):
    rows = []
    for name, (v, first, second) in K.items():
        for half, hv in ((first, 1), (second, 0)):
            hm = v == hv
            for (g, tl, p), m in M.items():
                if not m.any():
                    continue
                s = e1.score(dev, R.right, m & hm)
                rows.append(dict(conditioner=name, half=half, group=g, tier=tl, period=p,
                                 share_of_tier=float((m & hm).sum() / m.sum()), **s))
    return pd.DataFrame(rows)


def passes(df, keys, ok_third, ok_all):
    """One line per keys: whether it passes its bar (every third the group has, and all dev)."""
    out = []
    for k, d in df.groupby(keys, sort=False):
        x = d.set_index("period")
        thirds = [p for p in THIRD_NAMES if p in x.index and x.loc[p, "rows"] > 0]
        a = x.loc["all dev"]
        out.append(dict(zip(keys, k), thirds_ok=all(ok_third(x.loc[p]) for p in thirds), all_ok=bool(ok_all(a)),
                        passes=bool(all(ok_third(x.loc[p]) for p in thirds) and ok_all(a))))
    return pd.DataFrame(out)


# ---------------------------------------------------------------- the report

def table(head, lines):
    return m2.table(head, lines)


def pt(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:+.2f}"


def tiers_md(A, base):
    d = A[(A["candidate"] == "always 1") & (A["direction"] == "momentum") & (A["group"] == "all")]
    head = ["today's move", "share of rows %"] + [h for p, _ in PERIODS for h in (f"{p}: sign(RET_1) %", "always 1 %")]
    lines = []
    for _, tl in TIERS:
        x = d[d["tier"] == tl].set_index("period")
        cells = [tl, m1.pct(x.loc["all dev", "rows"] / base)]
        for p, _ in PERIODS:
            cells += [m2.f2(x.loc[p, "today"]), m2.f2(x.loc[p, "always1"])]
        lines.append(cells)
    return table(head, lines)


def replace_md(A, PA, g, tl):
    d = A[(A["group"] == g) & (A["tier"] == tl)]
    pa = PA[(PA["group"] == g) & (PA["tier"] == tl)].set_index(["candidate", "direction"])
    head = ["candidate", "momentum: minus sign(RET_1), points", "t", "reversal: points", "t", "the better one",
            "differs from sign(RET_1) on % of rows"] + [f"{p}: points" for p in THIRD_NAMES] + ["passes"]
    lines = []
    for name in d["candidate"].unique():
        x = d[d["candidate"] == name]
        a = x[x["period"] == "all dev"].set_index("direction")
        best = "momentum" if a.loc["momentum", "diff"] >= a.loc["reversal", "diff"] else "reversal"
        b = x[x["direction"] == best].set_index("period")
        cells = [name, pt(a.loc["momentum", "diff"]), m1.tt(a.loc["momentum", "t"]), pt(a.loc["reversal", "diff"]),
                 m1.tt(a.loc["reversal", "t"]), best, m1.pct(a.loc[best, "differs"])]
        cells += [pt(b.loc[p, "diff"]) if p in b.index else "-" for p in THIRD_NAMES]
        cells.append("yes" if pa.loc[(name, best), "passes"] else "")
        lines.append(cells)
    return table(head, lines)


def flip_md(B, PB, g, tl):
    d = B[(B["group"] == g) & (B["tier"] == tl)]
    pb = PB[(PB["group"] == g) & (PB["tier"] == tl)].set_index(["conditioner", "half"])
    head = ["conditioner", "half", "share of the tier %", "sign(RET_1) right, all dev %", "t"] + \
           [f"{p} %" for p in THIRD_NAMES] + ["flip passes"]
    lines = []
    for (name, half), x in d.groupby(["conditioner", "half"], sort=False):
        x = x.set_index("period")
        a = x.loc["all dev"]
        cells = [name, half, m1.pct(a["share_of_tier"]), m2.f2(a["accuracy"]), m1.tt(a["t"])]
        cells += [m2.f2(x.loc[p, "accuracy"]) if p in x.index and x.loc[p, "rows"] > 0 else "-" for p in THIRD_NAMES]
        cells.append("yes" if pb.loc[(name, half), "passes"] else "")
        lines.append(cells)
    return table(head, lines)


def report(A, B, PA, PB, n_rows):
    title = lambda g: f"**{'All groups' if g == 'all' else 'Group ' + g}**"      # noqa: E731
    tries_a, tries_b = len(PA), len(PB)
    L = ["# Size tiers: can another feature beat sign(RET_1) inside a tier of today's move?", "",
         "Dev rows only, from day 0 (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing. "
         "Made by `python ret1_tiers.py`; the method and the pass bars (written before the run) are in its "
         "docstring.", "",
         f"- Tries: {tries_a:,} for A (candidates x 2 directions x 4 tiers x 5 group sets) and {tries_b:,} for B "
         "(conditioners x 2 halves x 4 tiers x 5 group sets). At |t| of 3, about 1 in 700 tries passes by luck "
         "before the thirds are checked.", ""]
    pa, pb = PA[PA["passes"]], PB[PB["passes"]]
    L += ["## What passed", ""]
    if pa.empty and pb.empty:
        L += ["Nothing passed either bar, pooled or in any group.", ""]
    for label, p, cols in (("A, replace the call", pa, ["group", "tier", "candidate", "direction"]),
                           ("B, flip part of a tier", pb, ["group", "tier", "conditioner", "half"])):
        if not p.empty:
            L += [f"**{label}**", "", table(cols, [[str(r[c]) for c in cols] for r in p.to_dict("records")]), ""]
    L += ["## The tiers", "", tiers_md(A, n_rows), ""]
    L += ["## A. Replace sign(RET_1) inside a tier", "",
          "Points: accuracy minus sign(RET_1)'s on the same rows. The thirds are for the better direction.", ""]
    for _, tl in TIERS:
        L += [f"### Today's move {tl}", "", title("all"), "", replace_md(A, PA, "all", tl), ""]
    L += ["## B. Flip part of a tier", "",
          "Each half: how often sign(RET_1) is right there. Below 50% in every third (and t of -3 or less) means "
          "calling the opposite on that half gains.", ""]
    for _, tl in TIERS:
        L += [f"### Today's move {tl}", "", title("all"), "", flip_md(B, PB, "all", tl), ""]
    L += ["Per group: results/ret1_tiers_replace.csv, ret1_tiers_flip.csv, ret1_tiers_replace_passes.csv, "
          "ret1_tiers_flip_passes.csv."]
    return "\n".join(L) + "\n"


def main():
    dev = sc.load_dev()
    R = e1.Rows(dev)
    C = candidates(dev, R)
    K = conditioners(dev, R, C)
    M, _ = masks(dev, R)
    A = replace_table(dev, R, C, M)
    B = flip_table(dev, R, K, M)
    PA = passes(A, ["candidate", "direction", "group", "tier"], lambda r: r["diff"] > 0,
                lambda r: np.isfinite(r["t"]) and r["t"] >= T_PASS)
    PB = passes(B, ["conditioner", "half", "group", "tier"], lambda r: r["accuracy"] < 0.5,
                lambda r: np.isfinite(r["t"]) and r["t"] <= -T_PASS)
    os.makedirs(e1.OUT, exist_ok=True)
    A.to_csv(e1.out("ret1_tiers_replace.csv"), index=False)
    B.to_csv(e1.out("ret1_tiers_flip.csv"), index=False)
    PA.to_csv(e1.out("ret1_tiers_replace_passes.csv"), index=False)
    PB.to_csv(e1.out("ret1_tiers_flip_passes.csv"), index=False)
    with open(e1.out("ret1_tiers_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(A, B, PA, PB, R.n))
    print("A passes:\n", PA[PA["passes"]].to_string(index=False))
    print("B passes:\n", PB[PB["passes"]].to_string(index=False))
    print("wrote results/ret1_tiers_report.md")


if __name__ == "__main__":
    main()
