"""Step 3, first part (CLAUDE.md, "Restart", step 3, "Joining"): the agreement table that sets X, on dev.

    python agreement.py   -> results/agreement_pairs.csv, results/agreement_joins.csv, results/agreement_report.md

Dev rows only. Agreement reads no targets; feature 22 (one sweep try's partner) is measured on each window as in
step 2. No book is built or scored here.

For each decision, unit and floor (1.5 and 1.2): the series with a setting there (share above 0 in
results/grid_series.csv), each one's calls at its setting on the unit's rows in the window (+1 or -1 where it
votes, by its direction; silent elsewhere), and for every pair their agreement: the share of the rows both vote on
where they make the same call. Then, for X = 50%, 55%, ..., 100%: how many series join an uncapped book, in rank
order, when a series is skipped if it agrees with a member on more than X% of the rows both vote on.

Beside it, still without targets: how often each series makes `sign(RET_1)`'s call where it votes (RET_1 is a
feature), and, for the members at each X (K = 3, 5, uncapped), the share of the unit's rows where an equal vote
of those members calls against `sign(RET_1)`. A book can beat `sign(RET_1)` only on such rows.

Choices CLAUDE.md leaves open (DEFAULT):
- Rank order: the share, then the setting's floor, then its Sharpe (higher first), then the series id. Many shares
  tie at 1.00, so the floor often decides.
- Two series with no row they both vote on agree 0%: neither can repeat the other.
- `sign(RET_1)`'s call is up where RET_1 is 0 or missing, as in scoring.py (a vote of 0 calls 1).
"""
from __future__ import annotations

import os
import time as clock

import numpy as np
import pandas as pd

import features as ft
import grid
import scoring as sc

OUT = grid.OUT
XS = np.round(np.arange(0.50, 1.001, 0.05), 2)
KS = (3, 5, None)


def pct(x):
    return int(round(100 * x))


def against_col(x, k):
    """The joins column for X = x and K = k (None: uncapped)."""
    return f"against_{pct(x)}_{k or 'all'}"


def ret1_calls(ret1):
    """sign(RET_1)'s calls as +1 / -1: down only where RET_1 is below 0 (0 or missing calls up, as in scoring.py)."""
    return np.where(np.asarray(ret1, dtype=float) < 0, -1, 1).astype(np.int8)


def against_share(C, members, b):
    """The share of rows where the members' equal vote (the sign of their calls summed; 0 is no vote) calls against
    b, the sign(RET_1) calls."""
    if not members:
        return 0.0
    call = np.sign(C[members].sum(axis=0, dtype=np.int32))
    return float(((call != 0) & (call != b)).mean())


def calls_at(x, t, direction):
    """A cell's calls: +1 or -1 where it votes (|x - 0.5| > t, compared after rounding), times its direction (+1
    momentum, -1 reversal); 0 where it is silent."""
    x = np.asarray(x, dtype=float)
    d = np.where(np.isfinite(x), x - 0.5, 0.0)
    vote = np.round(np.abs(d), grid.DECIMALS) > t
    return (np.sign(d) * vote * direction).astype(np.int8)


def agreement(C):
    """C: calls (series x rows) of -1, 0, +1. Returns (agreement, rows both vote on), each series x series; agreement
    is 0 where no row has both."""
    P = (C > 0).astype(np.float32)
    M = (C < 0).astype(np.float32)
    V = P + M
    same = P @ P.T + M @ M.T
    both = V @ V.T
    with np.errstate(invalid="ignore", divide="ignore"):
        a = np.where(both > 0, same / both, 0.0)
    return a, both


def rank_order(d, tag):
    """The series with a setting (share above 0) in rank order (see the docstring)."""
    d = d[d[f"share_{tag}"] > 0]
    return d.sort_values([f"share_{tag}", f"floor_{tag}", f"sharpe_{tag}", "series"],
                         ascending=[False, False, False, True], kind="stable")


def join(n, A, x, k=None):
    """Members, as positions in rank order 0 .. n - 1: a series joins unless it agrees with a member on more than x of
    the rows both vote on; at most k members (None: uncapped)."""
    members = []
    for i in range(n):
        if all(A[i, m] <= x for m in members):
            members.append(i)
            if k is not None and len(members) == k:
                break
    return members


def setting_values(cols, defs, series, feature_col, partner_col, rows):
    x = cols[feature_col][rows]
    if not isinstance(partner_col, str) or partner_col == "":
        return x
    return grid.combine(x, cols[partner_col][rows], defs[series].form)


def main(out=OUT):
    t0 = clock.time()
    dev = sc.load_dev()
    X = dev.X
    slot = X["time"].to_numpy()
    F, cat = ft.compute_all(X)
    defs = {s.sid: s for s in grid.step1_series(pd.read_csv(os.path.join(OUT, "screen_singles.csv")),
                                               pd.read_csv(os.path.join(OUT, "screen_pairs_written.csv")),
                                               pd.read_csv(os.path.join(OUT, "screen_pairs_sweep.csv")), cat)}
    real = pd.read_csv(os.path.join(OUT, "grid_series.csv"), keep_default_na=False, na_values=[""])
    tags = [grid.TAGS[f] for f in grid.FLOORS]
    names = set()
    for tag in tags:
        for c in (f"feature_col_{tag}", f"partner_col_{tag}"):
            names |= {v for v in real[c].dropna().unique() if isinstance(v, str) and v}
    names.discard("f22")
    cols = {n: F[n].to_numpy(dtype=float) for n in sorted(names)}
    del F
    fr = grid.Frame(dev.date, dev.group, dev.y, dev.dates["time"].to_numpy())
    uses_22 = {s for s, g in defs.items() if g.uses_22}
    base = ret1_calls(X["RET_1"].to_numpy(dtype=float))
    print(f"setup {clock.time() - t0:.0f} s: {len(real)} grid lines, {len(cols)} columns", flush=True)
    pair_lines, join_lines, series_lines = [], [], []
    for w, d0 in enumerate(fr.decisions):
        rows_w = np.flatnonzero((dev.date >= fr.lo[w]) & (dev.date < fr.hi[w]))
        here = real[real["decision"] == d0]
        if here["series"].isin(uses_22).any():
            cols["f22"] = grid.f22_for_decision(X, dev.target, slot, d0)
        for unit in grid.UNITS:
            if not fr.active[unit][w]:
                continue
            rows = rows_w if unit == "all" else rows_w[dev.group[rows_w] == int(unit)]
            du = here[here["unit"] == unit]
            for F_, tag in zip(grid.FLOORS, tags):
                order = rank_order(du, tag)
                n = len(order)
                line = dict(decision=int(d0), unit=unit, floor=F_, with_setting=n)
                if n == 0:
                    join_lines.append(dict(line, **{f"members_{pct(x)}": 0 for x in XS},
                                           **{against_col(x, k): 0.0 for x in XS for k in KS}))
                    continue
                C = np.stack([calls_at(setting_values(cols, defs, r["series"], r[f"feature_col_{tag}"],
                                                      r[f"partner_col_{tag}"], rows),
                                       r[f"t_{tag}"], 1 if r[f"direction_{tag}"] == "momentum" else -1)
                              for r in order.to_dict("records")])
                A, both = agreement(C)
                votes = np.diag(both)
                ids = order["series"].tolist()
                b = base[rows]
                same_b = ((C == b[None, :]) & (C != 0)).sum(axis=1)
                for i in range(n):
                    series_lines.append((int(d0), unit, F_, i + 1, ids[i], len(rows), int(votes[i]),
                                         float(same_b[i] / votes[i]) if votes[i] else np.nan,
                                         float((votes[i] - same_b[i]) / len(rows))))
                    for j in range(i + 1, n):
                        pair_lines.append((int(d0), unit, F_, ids[i], ids[j], i + 1, j + 1, float(A[i, j]),
                                           int(both[i, j]), int(votes[i]), int(votes[j])))
                for x in XS:
                    m = join(n, A, x)
                    line[f"members_{pct(x)}"] = len(m)
                    for k in KS:
                        line[against_col(x, k)] = against_share(C, m[:k] if k else m, b)
                join_lines.append(line)
        if (w + 1) % 17 == 0:
            print(f"  {w + 1}/{len(fr.decisions)} decisions, {clock.time() - t0:.0f} s", flush=True)
    pairs = pd.DataFrame(pair_lines, columns=["decision", "unit", "floor", "series_a", "series_b", "rank_a",
                                              "rank_b", "agree", "rows_both", "votes_a", "votes_b"])
    joins = pd.DataFrame(join_lines)
    ser = pd.DataFrame(series_lines, columns=["decision", "unit", "floor", "rank", "series", "unit_rows", "votes",
                                              "same_as_ret1", "against_ret1_share"])
    os.makedirs(out, exist_ok=True)
    ser.to_csv(os.path.join(out, "agreement_series.csv"), index=False, float_format="%.4f")
    keyed = pairs.assign(first=np.minimum(pairs["series_a"], pairs["series_b"]),
                         second=np.maximum(pairs["series_a"], pairs["series_b"]))
    summary = (keyed.groupby(["unit", "floor", "first", "second"])
               .agg(windows=("agree", "size"), agree_median=("agree", "median"), agree_min=("agree", "min"),
                    agree_max=("agree", "max"), rows_both_median=("rows_both", "median"))
               .reset_index().rename(columns={"first": "series_a", "second": "series_b"}))
    summary.to_csv(os.path.join(out, "agreement_pairs.csv"), index=False, float_format="%.4f")
    joins.to_csv(os.path.join(out, "agreement_joins.csv"), index=False)
    secs = clock.time() - t0
    with open(os.path.join(out, "agreement_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(pairs, summary, joins, ser, secs, feature_families(defs)))
    for F_ in grid.FLOORS:
        j = joins[joins["floor"] == F_]
        med = j.groupby("unit")[["with_setting", "members_80", "members_90"]].median()
        print(f"bar {F_}: median per window (series with a setting / members at X 80% / at 90%):",
              {u: tuple(int(v) for v in med.loc[u]) for u in med.index})
    print(f"wrote {os.path.join(out, 'agreement_report.md')} ({secs / 60:.1f} min)")


def feature_families(defs):
    """Each series' feature families (its own feature, not its partner): e.g. {'f13z'} for f13z_k5|f14_top."""
    return {sid: frozenset(grid.family_of(c) for c in s.feature if c is not None) for sid, s in defs.items()}


def leaders(ser, unit, floor=1.2, n=10, min_windows=10):
    """The unit's series ranked first most often at a floor: median rank over the windows where each has a setting
    (at least min_windows), then more windows first. Columns: windows, rank, same (as sign(RET_1)), against."""
    s = ser[(ser["unit"] == unit) & (ser["floor"] == floor)]
    return (s.groupby("series").agg(windows=("rank", "size"), rank=("rank", "median"),
                                    same=("same_as_ret1", "median"), against=("against_ret1_share", "median"))
            .query("windows >= @min_windows").sort_values(["rank", "windows"], ascending=[True, False]).head(n))


def report(pairs, summary, joins, ser, secs, fams):
    L = ["# Restart, step 3 (first part): the agreement table for X", "",
         "Dev only; no targets (feature 22 as in step 2). Rules: CLAUDE.md, \"Restart\", step 3, \"Joining\"; the "
         "choices it leaves open are in `agreement.py`'s docstring. Made by `python agreement.py`.", "",
         "- Agreement of two series in a window: the share of the rows both vote on (at their settings) where they make "
         "the same call. 50% is what two unrelated calls give; 100% is the same call.",
         "- Joining: in rank order, a series is skipped if it agrees with a member on more than X%.", ""]
    L += ["## How much series agree (all pairs with settings, every window)", "",
          "| unit | bar | pairs | 10% | 25% | median | 75% | 90% | above 80% | above 90% |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for u in grid.UNITS:
        for F_ in grid.FLOORS:
            p = pairs[(pairs["unit"] == u) & (pairs["floor"] == F_) & (pairs["rows_both"] > 0)]["agree"]
            if p.empty:
                continue
            q = np.percentile(p, [10, 25, 50, 75, 90])
            L.append(f"| {u} | {F_} | {len(p):,} | " + " | ".join(f"{v:.0%}" for v in q)
                     + f" | {(p > 0.8).mean():.0%} | {(p > 0.9).mean():.0%} |")
    L += ["", "## Members of an uncapped book at each X (median per window)", "",
          "| unit | bar | with a setting | " + " | ".join(f"X {pct(x)}%" for x in XS) + " |",
          "| --- | --- | --- | " + " | ".join("---" for _ in XS) + " |"]
    for u in grid.UNITS:
        for F_ in grid.FLOORS:
            j = joins[(joins["unit"] == u) & (joins["floor"] == F_)]
            if j.empty:
                continue
            L.append(f"| {u} | {F_} | {j['with_setting'].median():.0f} | "
                     + " | ".join(f"{j[f'members_{pct(x)}'].median():.0f}" for x in XS) + " |")
    L += ["", "## The closest pairs (bar 1.2; median over the windows where both have a setting, at least 10)", ""]
    for u in grid.UNITS:
        s = summary[(summary["unit"] == u) & (summary["floor"] == 1.2) & (summary["windows"] >= 10)]
        if s.empty:
            continue
        top = s.sort_values("agree_median", ascending=False).head(12)
        L += [f"**{u}**: " + "; ".join(f"{r.series_a} / {r.series_b} {r.agree_median:.0%}"
                                       for r in top.itertuples()), ""]
    L += ["## Same feature or not (all pairs, every window)", "",
          "A pair shares a feature when both series read the same feature family (e.g. f10_k20|f39_top and "
          "f10_k20|f20_top, or f13z_k5|f14_top and f13z_k10|f14_top), with a different partner or lookback.", "",
          "| unit | bar | pairs | kind | 10% | 25% | median | 75% | 90% | above 80% | above 90% |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    same = np.array([bool(fams[a] & fams[b]) for a, b in zip(pairs["series_a"], pairs["series_b"])], dtype=bool)
    for u in grid.UNITS:
        for F_ in grid.FLOORS:
            m = (pairs["unit"] == u).to_numpy() & (pairs["floor"] == F_).to_numpy() & (pairs["rows_both"] > 0).to_numpy()
            for kind, sel in (("same feature", m & same), ("different", m & ~same)):
                p = pairs.loc[sel, "agree"]
                if p.empty:
                    continue
                q = np.percentile(p, [10, 25, 50, 75, 90])
                L.append(f"| {u} | {F_} | {len(p):,} | {kind} | " + " | ".join(f"{v:.0%}" for v in q)
                         + f" | {(p > 0.8).mean():.0%} | {(p > 0.9).mean():.0%} |")
    L += ["", "## How often a series makes `sign(RET_1)`'s call (every series with a setting, every window)", "",
          "Same call: the share of the rows a series votes on where its call is `sign(RET_1)`'s. Against: the rows "
          "where it calls the other way, as a share of the unit's rows in the window.", "",
          "| unit | bar | series-windows | 10% | 25% | median | 75% | 90% | 99% or more | under 90% | against (median) |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for u in grid.UNITS:
        for F_ in grid.FLOORS:
            s = ser[(ser["unit"] == u) & (ser["floor"] == F_) & ser["same_as_ret1"].notna()]
            if s.empty:
                continue
            q = np.percentile(s["same_as_ret1"], [10, 25, 50, 75, 90])
            L.append(f"| {u} | {F_} | {len(s):,} | " + " | ".join(f"{v:.0%}" for v in q)
                     + f" | {(s['same_as_ret1'] >= 0.99).mean():.0%} | {(s['same_as_ret1'] < 0.9).mean():.0%}"
                     + f" | {s['against_ret1_share'].median():.1%} |")
    L += ["", "## The series ranked first most often (bar 1.2; medians over the windows where each has a setting)", "",
          "| unit | series | windows | median rank | same call as `sign(RET_1)` | against (share of the unit's rows) |",
          "| --- | --- | --- | --- | --- | --- |"]
    lead = {u: leaders(ser, u) for u in grid.UNITS}
    for u in grid.UNITS:
        for r in lead[u].itertuples():
            L.append(f"| {u} | {r.Index} | {r.windows} | {r.rank:.0f} | {r.same:.0%} | {r.against:.1%} |")
    L += ["", "## Agreement among those series (bar 1.2; median over the windows where both have a setting)", ""]
    for u in grid.UNITS:
        names = lead[u].index.tolist()
        if len(names) < 2:
            continue
        sm = summary[(summary["unit"] == u) & (summary["floor"] == 1.2)]
        look = {}
        for r in sm.itertuples():
            look[(r.series_a, r.series_b)] = look[(r.series_b, r.series_a)] = r.agree_median
        L += [f"**{u}**", "", "| series | " + " | ".join(str(i + 1) for i in range(len(names))) + " |",
              "| --- | " + " | ".join("---" for _ in names) + " |"]
        for i, a in enumerate(names):
            cells = ["-" if a == b else (f"{look[(a, b)]:.0%}" if (a, b) in look else "") for b in names]
            L.append(f"| {i + 1}. {a} | " + " | ".join(cells) + " |")
        L.append("")
    xs = [x for x in XS if pct(x) in (50, 60, 70, 80, 85, 90, 95, 100)]
    L += ["", "## Rows where an equal vote of the members calls against `sign(RET_1)` (median per window)", "",
          "Share of the unit's rows in the window. A book can beat `sign(RET_1)` only on these rows; on the rest it "
          "makes the same call. Equal vote only (weighted and ranked differ a little).", "",
          "| unit | bar | K | " + " | ".join(f"X {pct(x)}%" for x in xs) + " |",
          "| --- | --- | --- | " + " | ".join("---" for _ in xs) + " |"]
    for u in grid.UNITS:
        for F_ in grid.FLOORS:
            j = joins[(joins["unit"] == u) & (joins["floor"] == F_)]
            if j.empty:
                continue
            for k in KS:
                L.append(f"| {u} | {F_} | {k or 'uncapped'} | "
                         + " | ".join(f"{j[against_col(x, k)].median():.1%}" for x in xs) + " |")
    L += ["", f"Run time: {secs / 60:.1f} min. Files: results/agreement_pairs.csv (per unit, bar and pair, over "
          "windows), results/agreement_joins.csv (per decision, unit and bar), results/agreement_series.csv (per "
          "decision, unit, bar and series)."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
