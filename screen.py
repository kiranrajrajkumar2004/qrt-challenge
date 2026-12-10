"""Step 1 of the restart (CLAUDE.md, "Restart", Kiran 10 Dec): the screen on all dev, from day 0. Is there any
information? This file screens the singles; the pairs and the sweep come after them.

    python screen.py      -> results/screen_singles.csv, results/screen_ideas.csv, results/screen_report.md

Dev rows only (time 0-2015); the embargo and the sealed block are never read (rule 2).

The rules are CLAUDE.md's step 1. Choices it leaves open are marked DEFAULT:
- Series: every voting column of features.compute_all (features 1-21 and 23-37, each variant and lookback),
  in five group sets: all groups (shared) and each group alone. Conditioners are never screened alone.
- Buckets: in a group set, a value's bucket is floor(10 x its mid-rank percentile among the set's values),
  capped at 9, so equal values share a bucket (DEFAULT: mid-ranks, as in features.py). The top and bottom
  buckets are the highest and lowest that hold rows.
- Tail edge = the share of rows with target > 0 in the top bucket minus the share in the bottom bucket.
- Random copies: 100 per series. The values are cut into 30-slot blocks (time // 30) and the blocks are
  shuffled in time: per allocation for an allocation's own feature, per group for a group's (whole
  (TS, GROUP) cells move), and across dates for a market feature (whole dates move). The same 100 shuffles
  serve every series of a level (DEFAULT). A copy's values keep their buckets where they stay inside their
  group set; a market copy is bucketed again against the set's values.
- Beats the copies: |tail edge| strictly above at least 95 of the 100 copies' |tail edge|.
- Same sign in each third of dev (time 0-671, 672-1343, 1344-2015). A third counts only where both tail
  buckets hold at least 100 rows of the set in it, and at least 2 thirds must count (DEFAULT).
- Shared: the same sign in at least 3 groups that count. Per group: in at least 2 of the group's 3 turnover
  thirds that count (rows ranked by MEDIAN_DAILY_TURNOVER within the group that day, mid-ranks, cut at 1/3
  and 2/3).
- Features 4 and 13 (one idea each): in a group set, the idea passes when all three presets pass, each at any
  of its lookbacks, in one direction. Only the z-score columns go on (screen_ideas.csv).
"""
from __future__ import annotations

import os
import time as clock

import numpy as np
import pandas as pd

import features as ft
import scoring as sc

OUT = os.path.join(sc.HERE, "results")
N_COPIES, BLOCK, SEED = 100, 30, 0
BEAT = 95
MIN_TAIL_ROWS = 100
THIRDS = ((0, 671), (672, 1343), (1344, 2015))
GROUPS = (1, 2, 3, 4)
SETS = ("all",) + GROUPS
PRESET_IDEAS = (4, 13)


# ---------------------------------------------------------------- buckets and tail edges

def bucket_of(values, reference):
    """Bucket 0-9 of each value by its mid-rank percentile among `reference` (sorted, finite); -1 for NaN."""
    out = np.full(len(values), -1, dtype=np.int16)
    ok = np.isfinite(values)
    if not ok.any() or len(reference) == 0:
        return out
    v = values[ok]
    lo = np.searchsorted(reference, v, "left")
    hi = np.searchsorted(reference, v, "right")
    pct = (lo + 0.5 * (hi - lo)) / len(reference)
    out[ok] = np.minimum((pct * 10).astype(np.int16), 9)
    return out


def set_buckets(v, members):
    """Per group set: the bucket of each row among the set's rows (-1 outside the set or NaN), and the set's
    sorted values (for re-bucketing a market copy)."""
    b, refs = {}, {}
    for s, m in members.items():
        ref = np.sort(v[m & np.isfinite(v)])
        bs = np.full(len(v), -1, dtype=np.int16)
        bs[m] = bucket_of(v[m], ref)
        b[s], refs[s] = bs, ref
    return b, refs


def tails(b, y, mask=None):
    """(top bucket, bottom bucket, share up in each, rows in each) over the rows with a bucket (and in mask)."""
    m = b >= 0 if mask is None else (b >= 0) & mask
    n = np.bincount(b[m], minlength=10)
    up = np.bincount(b[m], weights=y[m], minlength=10)
    full = np.flatnonzero(n)
    if len(full) < 2:
        return None
    t, o = full[-1], full[0]
    return t, o, up[t] / n[t], up[o] / n[o], n[t], n[o]


def edge_in(b, y, top, bottom, mask):
    """Tail edge on the rows in mask with the given tail buckets; NaN when a tail holds fewer than
    MIN_TAIL_ROWS rows."""
    mt, mb = mask & (b == top), mask & (b == bottom)
    nt, nb = mt.sum(), mb.sum()
    if nt < MIN_TAIL_ROWS or nb < MIN_TAIL_ROWS:
        return np.nan
    return y[mt].mean() - y[mb].mean()


def copy_edge(b, y, top, bottom):
    """Tail edge of a copy, with the real series' tail buckets."""
    nt, nb = (b == top).sum(), (b == bottom).sum()
    if nt == 0 or nb == 0:
        return 0.0
    return y[b == top].mean() - y[b == bottom].mean()


# ---------------------------------------------------------------- random copies: 30-slot blocks shuffled in time

def block_perms(unit, slot, n_copies, rng):
    """n_copies permutations p of the items (rows, cells or dates): item i takes the value of item p[i]. Within
    each unit, the items are cut into blocks of BLOCK slots and the blocks are put in a random order; the items
    keep their time order inside a block, and each unit keeps its own values."""
    unit = np.asarray(unit, dtype=np.int64)
    slot = np.asarray(slot, dtype=np.int64)
    ub = pd.factorize(unit * 100_000 + slot // BLOCK)[0]
    target = np.lexsort((slot, unit))
    out = np.empty((n_copies, len(slot)), dtype=np.int32)
    for c in range(n_copies):
        key = rng.random(ub.max() + 1)[ub]
        source = np.lexsort((slot, key, unit))
        out[c, target] = source
    return out


class Copies:
    """The shuffles for every level, as row maps: a copy of a series takes value v[src[i]] at row i."""

    def __init__(self, X, date, group, n_copies=N_COPIES, seed=SEED):
        rng = np.random.default_rng(seed)
        slot = X["time"].to_numpy()
        alloc = pd.factorize(X["ALLOCATION"])[0]
        self.row = block_perms(alloc, slot, n_copies, rng)
        cell, keys = pd.factorize(date.astype(np.int64) * 10 + group)
        rep = np.zeros(len(keys), dtype=np.int32)
        rep[cell[::-1]] = np.arange(len(cell), dtype=np.int32)[::-1]    # the first row of each cell
        cell_group = np.asarray(keys) % 10
        cell_slot = slot[rep]
        cperm = block_perms(cell_group, cell_slot, n_copies, rng)
        self.cell = rep[cperm][:, cell]                                  # row i takes the source cell's first row
        dates, drep = np.unique(date, return_index=True)
        dperm = block_perms(np.zeros(len(dates)), slot[drep], n_copies, rng)
        pos = np.searchsorted(dates, date)
        self.date_src = drep.astype(np.int32)[dperm][:, pos]             # row i takes the source date's first row
        self.n = n_copies


# ---------------------------------------------------------------- the screen of one series

def screen_series(name, v, level, y, members, thirds, groups_of_rows, turnover_third, copies):
    """One line per group set: the real tail edge, the copies, and the pass tests."""
    b, refs = set_buckets(v, members)
    lines = []
    for s in SETS:
        m = members[s]
        t = tails(b[s], y, m)
        line = dict(series=name, group_set=s, rows=int((b[s] >= 0).sum()))
        if t is None:
            lines.append(dict(line, passes=False, note="fewer than two buckets"))
            continue
        top, bottom, pt, pb, nt, nb = t
        edge = pt - pb
        if level == "ts":
            cop = np.empty(copies.n)
            for c in range(copies.n):
                vb = np.full(len(v), -1, dtype=np.int16)
                vb[m] = bucket_of(v[copies.date_src[c]][m], refs[s])
                cop[c] = copy_edge(vb[m], y[m], top, bottom)
        else:
            src = copies.row if level == "row" else copies.cell
            bm, ym = b[s], y
            cop = np.array([copy_edge(bm[src[c]][m], ym[m], top, bottom) for c in range(copies.n)])
        beaten = int((np.abs(edge) > np.abs(cop)).sum())
        third_edges = [edge_in(b[s], y, top, bottom, m & (thirds == i)) for i in range(3)]
        counted = [e for e in third_edges if np.isfinite(e)]
        thirds_ok = len(counted) >= 2 and all(np.sign(e) == np.sign(edge) for e in counted)
        if s == "all":
            cross = [edge_in(b[s], y, top, bottom, m & (groups_of_rows == g)) for g in GROUPS]
            counted_x = [e for e in cross if np.isfinite(e)]
            cross_ok = sum(np.sign(e) == np.sign(edge) for e in counted_x) >= 3
        else:
            cross = [edge_in(b[s], y, top, bottom, m & (turnover_third == i)) for i in range(3)]
            counted_x = [e for e in cross if np.isfinite(e)]
            cross_ok = sum(np.sign(e) == np.sign(edge) for e in counted_x) >= 2
        line.update(top_bucket=int(top), bottom_bucket=int(bottom), rows_top=int(nt), rows_bottom=int(nb),
                    up_top=pt, up_bottom=pb, edge=edge, direction="momentum" if edge > 0 else "reversal",
                    copies_beaten=beaten, copy_edge_95=float(np.sort(np.abs(cop))[BEAT - 1]),
                    edge_third1=third_edges[0], edge_third2=third_edges[1], edge_third3=third_edges[2],
                    thirds_ok=bool(thirds_ok), cross_1=cross[0], cross_2=cross[1], cross_3=cross[2],
                    cross_4=cross[3] if len(cross) > 3 else np.nan, cross_ok=bool(cross_ok),
                    beats_copies=beaten >= BEAT)
        line["passes"] = bool(line["beats_copies"] and thirds_ok and cross_ok)
        lines.append(line)
    return lines


def ideas_table(singles, catalog):
    """Features 4 and 13: an idea passes in a group set when all three presets pass, in one direction."""
    rows = []
    cat = catalog.set_index("name")
    for f in PRESET_IDEAS:
        for s in SETS:
            d = singles[(singles["feature"] == f) & (singles["group_set"].astype(str) == str(s)) & singles["passes"]]
            dirs = {v: set(d.loc[d["variant"] == v, "direction"]) for v in ("pct", "z", "mm")}
            common = set.intersection(*dirs.values()) if all(dirs.values()) else set()
            z_cols = [n for n in d.loc[(d["variant"] == "z"), "series"] if cat.loc[n, "feature"] == f]
            rows.append(dict(idea=f, group_set=s, pct=",".join(sorted(dirs["pct"])), z=",".join(sorted(dirs["z"])),
                             mm=",".join(sorted(dirs["mm"])), passes=len(common) == 1,
                             direction=next(iter(common)) if len(common) == 1 else "",
                             z_columns_on=";".join(z_cols) if len(common) == 1 else ""))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the report

def pts(x):
    return "-" if x is None or not np.isfinite(x) else f"{100 * x:+.2f}"


def report(singles, ideas, n_series, secs):
    goes_on = singles["goes_on"]
    L = ["# Restart, step 1: the screen of the singles (all dev, from day 0)", "",
         "Dev rows only (time 0-2015); the sealed block stays closed. Rules: CLAUDE.md, \"Restart\", step 1; the "
         "choices it leaves open are in `screen.py`'s docstring. Made by `python screen.py`.", "",
         f"- Series: {n_series} voting columns (features 1-21 and 23-37, each variant and lookback) in 5 group sets: "
         f"{len(singles):,} tries. 100 random copies each.",
         "- Tail edge: the share of rows going up tomorrow in the series' top bucket (of 10) minus in its bottom "
         "bucket, in points. Positive = momentum (a high value calls up), negative = reversal.",
         f"- Passing: {int(singles['passes'].sum())} of {len(singles):,} tries; going on to step 2 (after the "
         f"rule for 4 and 13): {int(goes_on.sum())}.", ""]
    for s in SETS:
        d = singles[(singles["group_set"].astype(str) == str(s)) & goes_on].copy()
        d = d.reindex(d["edge"].abs().sort_values(ascending=False).index)
        title = "Shared (all groups)" if s == "all" else f"Group {s}"
        L += [f"## {title}: {len(d)} going on", ""]
        if d.empty:
            L += ["None.", ""]
            continue
        cross = "groups 1-4" if s == "all" else "turnover thirds low-mid-high"
        head = ["series", "direction", "tail edge", "copies beaten", "thirds 1-2-3", cross]
        lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
        for r in d.to_dict("records"):
            th = " / ".join(pts(r[f"edge_third{i}"]) for i in (1, 2, 3))
            cr = " / ".join(pts(r[f"cross_{i}"]) for i in ((1, 2, 3, 4) if s == "all" else (1, 2, 3)))
            lines.append("| " + " | ".join([r["series"], r["direction"], pts(r["edge"]), str(r["copies_beaten"]), th,
                                            cr]) + " |")
        L += lines + [""]
    L += ["## Features 4 and 13 (all three presets must pass, in one direction)", "",
          "| idea | group set | pct | z | mm | passes |", "| --- | --- | --- | --- | --- | --- |"]
    for r in ideas.to_dict("records"):
        L.append(f"| {r['idea']} | {r['group_set']} | {r['pct'] or '-'} | {r['z'] or '-'} | {r['mm'] or '-'} | "
                 f"{'yes' if r['passes'] else ''} |")
    L += ["", f"Run time: {secs / 60:.1f} min. Files: results/screen_singles.csv (every try), results/screen_ideas.csv."]
    return "\n".join(L) + "\n"


def main():
    t0 = clock.time()
    dev = sc.load_dev()
    X = dev.X
    y = dev.y.astype(float)
    slot = X["time"].to_numpy()
    group = dev.group
    F, cat = ft.compute_all(X)
    voting = cat[cat["role"] == "vote"].reset_index(drop=True)
    members = {"all": np.ones(len(X), dtype=bool), **{g: group == g for g in GROUPS}}
    thirds = np.full(len(X), -1)
    for i, (a, b) in enumerate(THIRDS):
        thirds[(slot >= a) & (slot <= b)] = i
    cell = pd.factorize(dev.date.astype(np.int64) * 10 + group)[0]
    tov = X["MEDIAN_DAILY_TURNOVER"].to_numpy(dtype=float)
    tpct = ft._pct_within(np.where(np.isfinite(tov), tov, np.nan), cell)
    turnover_third = np.full(len(X), -1)
    has_tov = np.isfinite(tpct)
    turnover_third[has_tov] = np.minimum((tpct[has_tov] * 3).astype(int), 2)
    copies = Copies(X, dev.date, group)
    print(f"setup {time_since(t0)}: {len(voting)} series x {len(SETS)} group sets, {N_COPIES} copies", flush=True)
    lines = []
    for i, c in enumerate(voting.to_dict("records")):
        lines += [dict(l, feature=c["feature"], variant=c["variant"], k=c["k"], level=c["level"])
                  for l in screen_series(c["name"], F[c["name"]].to_numpy(dtype=float), c["level"], y, members,
                                         thirds, group, turnover_third, copies)]
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(voting)} series, {time_since(t0)}", flush=True)
    singles = pd.DataFrame(lines)
    ideas = ideas_table(singles, cat)
    on = singles["passes"] & ~singles["feature"].isin(PRESET_IDEAS)
    for r in ideas[ideas["passes"]].to_dict("records"):
        on |= singles["series"].isin(r["z_columns_on"].split(";")) & (singles["group_set"].astype(str) == str(r["group_set"])) \
            & singles["passes"]
    singles["goes_on"] = on
    os.makedirs(OUT, exist_ok=True)
    singles.to_csv(os.path.join(OUT, "screen_singles.csv"), index=False)
    ideas.to_csv(os.path.join(OUT, "screen_ideas.csv"), index=False)
    secs = clock.time() - t0
    with open(os.path.join(OUT, "screen_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(singles, ideas, len(voting), secs))
    summary = singles.groupby(singles["group_set"].astype(str))[["passes", "goes_on"]].sum()
    print(summary.to_string())
    print(f"wrote results/screen_report.md ({secs / 60:.1f} min)")


def time_since(t0):
    return f"{clock.time() - t0:.0f} s"


if __name__ == "__main__":
    main()
