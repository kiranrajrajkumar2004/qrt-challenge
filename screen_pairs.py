"""Step 1 of the restart, second part (CLAUDE.md, "Restart", Kiran 10 Dec): the pairs and the sweep, on all dev from
day 0. Does a partner add information to a feature?

    python screen_pairs.py   -> results/screen_pairs_written.csv, results/screen_pairs_sweep.csv,
                                results/screen_pairs_report.md
    python screen_pairs.py --move-missing --alone-all-rows --tag literal
                             -> the same with choices 1 and 2 below turned off, as results/screen_pairs_literal_*

Dev rows only (time 0-2015); the embargo and the sealed block are never read (rule 2).

The tries, fixed in CLAUDE.md before the run (step 1, "Then the pairs and the sweep"). Choices it leaves open are
marked DEFAULT.
- The written pairs P1-P8, at each lookback of their feature. A partner takes its feature's lookback (f06 capped
  at 10, as in the 8 Dec code); 25 and 26 run at each of theirs. The forms are the 8 Dec code's (pairs.py), and
  P6-P8 are written the same way:
    P1  f15 where beta (f17) is in its top half;
    P2  f09 flipped by flow (f18): 0.5 + (x9 - 0.5) x sign(x18 - 0.5);
    P3  f09 where turnover (f20) is in its bottom half;
    P4  f02 where group volatility (f06) is in its bottom half;
    P5  f09 flipped by follow-through (f22);
    P6  f23 flipped by the group's follow-through (f25);
    P7  f24 flipped by follow-through across strategies (f26);
    P8  f28 where turnover (f20) is in its bottom half (the slow half).
  That is 26 tries in each group set.
- The sweep: every voting feature at the lookback with its largest |tail edge| in the group set (measured here
  the same way as in the singles screen), 4 and 13 as their z-score preset. Each one is crossed with each
  conditioner column (f05; f06 and f14 at 3, 5, 10; f17; f20; f22; f25, f26 and f31 at 3, 5, 10, 20; f37;
  and the report-day conditioners f38 and f39, added by Kiran 10 Dec), in its top half and in its bottom
  half. Each variant of 3 (a, b) and of 27 (h1-h4) counts as its own feature (DEFAULT, like the 8 Dec code's
  families).
- A conditioner pair's series is the feature on the rows where the partner is in the half (top: above 0.5;
  bottom: below 0.5), missing elsewhere. A flip pair's series is the flipped value wherever both have a reading.
  Each series is bucketed like a single: 10 equal-count buckets (mid-ranks) among the group set's rows with a
  value. Values are rounded to 12 decimals first, so a flipped value equals its mirror (DEFAULT).

The tests (CLAUDE.md step 1, "A pair passes when both", and "Pairs"):
- Gain = |tail edge of the pair| minus |tail edge of its feature alone|.
  - Choice 2 (kept by Kiran, 10 Dec, after a run without it; --alone-all-rows turns it off): "alone" is the feature on
    the set's rows where the partner has a reading. For every partner but f31 (26% of rows) and f20 (99%) that
    is every row.
  - Why: f31 has a reading only where SIGNED_VOLUME_1 is there: report days and the allocations that report
    daily (38 and 39), where momentum is far weaker or far stronger than elsewhere. On all rows, that effect
    would count as f31's gain.
- 100 random copies. The partner is shuffled; the feature is not.
  - Its values are cut into 30-slot blocks and shuffled in time: per allocation for an allocation's own partner
    (14, 17, 18, 31, 37), per group (whole cells) for a group's (5, 6, 25, 26), and across all dates (whole
    dates) for a market one (38).
  - Turnover (20), follow-through (22) and reports daily (39) barely change in time: a time-shuffled f20 keeps
    89% of rows in the same half, f22 is fixed within a third, and 39 is an allocation's habit. So, as CLAUDE.md
    "Pairs" says for 20 and 22, they are swapped between allocations in the same group instead. In each
    (TS, GROUP) cell the values are dealt out by a random order of the group's allocations, the same order every
    day (DEFAULT).
  - Choice 1 (kept by Kiran, 10 Dec, after a run without it; --move-missing turns it off): a copy keeps the partner's
    missing rows in place, and the values move only among the rows with a reading. It changes nothing for a
    partner with a reading on every row. For f31 (missing on 74% of rows), moving the missing rows too would move
    the pair's votes onto other rows. In the 3-copy plumbing run that alone set the sweep's bar at +8 to +13
    points.
  - Copy c uses the same block keys for every partner of a level (DEFAULT).
- A pair must beat its feature alone: a gain above 0 (CLAUDE.md "Pairs": a conditioner pair "joins only if it
  beats the feature alone"). A random flip wipes out a strong feature's edge, so beating flipped copies does not
  show this by itself.
- A written pair beats its copies when its gain is strictly above the gain of at least 95 of its 100 copies.
- A sweep try must beat "the best copy over all its tries in the group set" (Kiran, 7 Dec), on the standardized
  scale (Kiran, 10 Dec). Each try's gains are first put on the scale of its own copies, (gain - the copies'
  mean) / their standard deviation; then each copy's best over the set's tries is taken. The raw reading (each
  copy's best raw gain) is kept in the CSV for the record: there the noisiest tries set the bar for all of them.
- And its own tail edge passes the singles' tests:
  - the same sign in each third that counts (at least 2 must count);
  - the same sign in at least 3 of the 4 groups (shared), or in 2 of the group's 3 turnover thirds (per group);
  - a part counts only when both tail buckets hold at least 100 rows of it.
- A copy with fewer than two buckets has a tail edge of 0.
- Feature 22: for each third's rows, measured on the other two thirds (features.follow_through_blocks).
- The direction is the sign of the pair's own tail edge. A written pair's reasoned direction is reported but
  not required (DEFAULT: the singles and the grid read the direction from the data).
"""
from __future__ import annotations

import argparse
import os
import shutil
import tempfile
import time as clock
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import features as ft
import scoring as sc
import screen as scr

OUT = scr.OUT
N_COPIES, BEAT, MIN_TAIL_ROWS, BLOCK = scr.N_COPIES, scr.BEAT, scr.MIN_TAIL_ROWS, scr.BLOCK
SETS, GROUPS, THIRDS = scr.SETS, scr.GROUPS, scr.THIRDS
SEED = 10
DECIMALS = 12
HALVES = ("top", "bottom")
SWAPPED = ("f20", "f22", "f39")                            # barely change in time: swapped between allocations
SKIP_FAMILIES = ("f04pct", "f04mm", "f13pct", "f13mm")     # 4 and 13 go in as their z-score preset
WORKERS = max(1, min(12, (os.cpu_count() or 2) // 2))      # one per physical core
TOP, BOTTOM, MIDDLE, MISSING = 1, -1, 0, 2                 # a partner's code on a row

REASONS = {
    "P1": ("reversal", "15 x 17: an allocation that usually moves with its group but lagged it today catches up tomorrow"),
    "P2": ("momentum", "18 x 9: a move backed by flow in the same direction continues; a move against the flow reverts"),
    "P3": ("momentum", "20 x 9: momentum holds for slow, low-turnover allocations and fades for fast ones"),
    "P4": ("momentum", "2 x 6: group momentum holds in calm stretches and fades in wild ones"),
    "P5": ("momentum", "9 x 22: momentum for trend-like allocations (top half of 22), reversal for reverting ones"),
    "P6": ("momentum", "23 x 25: today's move follows the group's recent habit: momentum where 25 is high, reversal where low"),
    "P7": ("momentum", "24 x 26: the move against the group, switched the same way by follow-through across strategies (26)"),
    "P8": ("momentum", "28 x 20: the fast half's move today calls tomorrow for the slow half"),
}


def written_tries():
    """(pair, k, feature column, partner column, form); form is 'top' or 'bottom' (a conditioner pair) or 'flip'."""
    t = [("P1", None, "f15", "f17", "top")]
    t += [("P2", k, f"f09_k{k}", f"f18_k{k}", "flip") for k in ft.KS]
    t += [("P3", k, f"f09_k{k}", "f20", "bottom") for k in ft.KS]
    t += [("P4", k, f"f02_k{k}", f"f06_k{min(k, 10)}", "bottom") for k in ft.KS]
    t += [("P5", k, f"f09_k{k}", "f22", "flip") for k in ft.KS]
    t += [("P6", k, "f23", f"f25_k{k}", "flip") for k in ft.KS]
    t += [("P7", k, "f24", f"f26_k{k}", "flip") for k in ft.KS]
    t += [("P8", None, "f28", "f20", "bottom")]
    return t


# ---------------------------------------------------------------- tail edges from value indices

def value_index(v):
    """Each row's place among the sorted distinct values of v (finite, rounded to DECIMALS), and the number of
    distinct values nu. A missing value gets place nu."""
    ok = np.isfinite(v)
    u, inv = np.unique(np.round(v[ok], DECIMALS), return_inverse=True)
    idx = np.full(len(v), len(u), dtype=np.int32)
    idx[ok] = inv
    return idx, len(u)


def flip_index(v):
    """For a flip pair on feature v: each row's place among the sorted distinct values of 0.5 + d, 0.5 - d and
    0.5 (d = v - 0.5), for a partner above its middle (row 0, which is v itself), below it (row 1) and at it
    (row 2); and nu. A missing value gets place nu."""
    ok = np.isfinite(v)
    d = v[ok] - 0.5
    plus, minus = np.round(0.5 + d, DECIMALS), np.round(0.5 - d, DECIMALS)
    u = np.unique(np.concatenate([plus, minus, [0.5]]))
    out = np.full((3, len(v)), len(u), dtype=np.int32)
    out[0, ok] = np.searchsorted(u, plus)
    out[1, ok] = np.searchsorted(u, minus)
    out[2, ok] = np.searchsorted(u, 0.5)
    return out, len(u)


def code_of(v):
    """A partner's code on each row: TOP above its middle (0.5), BOTTOM below, MIDDLE at it, MISSING without a reading."""
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(v), MISSING, np.sign(v - 0.5)).astype(np.int8)


def flip_place(fi, nu, code):
    """The place of each row of a flip pair, given its partner's codes."""
    return np.where(code == TOP, fi[0], np.where(code == BOTTOM, fi[1], np.where(code == MIDDLE, fi[2], nu)))


def counts(idx, y01, nu):
    """Rows, and rows up, at each distinct value (missing rows, at place nu, are left out)."""
    b = np.bincount(2 * idx.astype(np.int64) + y01, minlength=2 * nu + 2)
    up = b[1:2 * nu:2]
    return b[0:2 * nu:2] + up, up


def edge_from(cnt, up):
    """Tail edge from the rows and rows up at each distinct value (sorted): 10 mid-rank buckets, the top bucket's
    share up minus the bottom bucket's (the highest and lowest buckets that hold rows). Returns
    (edge, top, bottom, rows per bucket, rows up per bucket, bucket of each value), or None below two buckets."""
    n = cnt.sum()
    if n == 0:
        return None
    lo = np.cumsum(cnt) - cnt
    bkt = np.minimum(((lo + 0.5 * cnt) / n * 10).astype(np.int16), 9)
    nb = np.bincount(bkt, weights=cnt, minlength=10)
    ub = np.bincount(bkt, weights=up, minlength=10)
    full = np.flatnonzero(nb)
    if len(full) < 2:
        return None
    t, o = int(full[-1]), int(full[0])
    return ub[t] / nb[t] - ub[o] / nb[o], t, o, nb, ub, bkt


def part_edges(rb, y01, part, n_parts, top, bottom):
    """Tail edge in each part (0 .. n_parts - 1) with the series' tail buckets; NaN where a tail holds fewer
    than MIN_TAIL_ROWS rows of the part. rb: each row's bucket (-1 = no value); part: each row's part (-1 = none)."""
    m = (rb >= 0) & (part >= 0)
    key = part[m].astype(np.int64) * 10 + rb[m]
    n = np.bincount(key, minlength=10 * n_parts).reshape(n_parts, 10)
    u = np.bincount(key, weights=y01[m], minlength=10 * n_parts).reshape(n_parts, 10)
    out = np.full(n_parts, np.nan)
    ok = (n[:, top] >= MIN_TAIL_ROWS) & (n[:, bottom] >= MIN_TAIL_ROWS)
    out[ok] = u[ok, top] / n[ok, top] - u[ok, bottom] / n[ok, bottom]
    return out


def parts_ok(edge, thirds, cross, shared):
    """The singles' tests: the same sign in each third that counts (at least 2), and in at least 3 groups that
    count (shared) or 2 turnover thirds that count (per group)."""
    t = thirds[np.isfinite(thirds)]
    c = cross[np.isfinite(cross)]
    thirds_ok = len(t) >= 2 and bool(np.all(np.sign(t) == np.sign(edge)))
    cross_ok = int(np.sum(np.sign(c) == np.sign(edge))) >= (3 if shared else 2)
    return thirds_ok, cross_ok


# ---------------------------------------------------------------- random copies of a partner

def make_context(alloc, slot, cell, group, date, n_copies, seed):
    """What the copies need: each row's allocation, slot, (TS, GROUP) cell and date, the 30-slot blocks of each
    allocation, of each group's cells and of the dates, and one random key per block (or per allocation, for the
    swap) and copy."""
    alloc = pd.factorize(np.asarray(alloc))[0].astype(np.int64)
    slot = np.asarray(slot, dtype=np.int64)
    cell = pd.factorize(np.asarray(cell))[0].astype(np.int64)
    date = pd.factorize(np.asarray(date))[0].astype(np.int64)
    group = np.asarray(group, dtype=np.int64)
    row_block = pd.factorize(alloc * 100_000 + slot // BLOCK)[0]
    cell_first = np.unique(cell, return_index=True)[1]
    cell_group, cell_slot = group[cell_first], slot[cell_first]
    cell_block = pd.factorize(cell_group * 100_000 + cell_slot // BLOCK)[0]
    date_first = np.unique(date, return_index=True)[1]
    date_slot = slot[date_first]
    date_block = pd.factorize(date_slot // BLOCK)[0]
    rng = np.random.default_rng(seed)
    return dict(alloc=alloc, slot=slot, cell=cell, row_block=row_block, cell_first=cell_first, cell_group=cell_group,
                cell_slot=cell_slot, cell_block=cell_block, date=date, date_first=date_first, date_slot=date_slot,
                date_block=date_block,
                keys_row=rng.random((n_copies, row_block.max() + 1)),
                keys_cell=rng.random((n_copies, cell_block.max() + 1)),
                keys_alloc=rng.random((n_copies, alloc.max() + 1)),
                keys_date=rng.random((n_copies, date_block.max() + 1)))


def block_sources(unit, slot, keys_of_items):
    """Item i takes the value of item p[i]: within each unit, its items in time order receive the unit's items
    with the 30-slot blocks put in key order (time order inside a block)."""
    p = np.empty(len(slot), dtype=np.int64)
    p[np.lexsort((slot, unit))] = np.lexsort((slot, keys_of_items, unit))
    return p


def copy_codes(v, level, n_copies, ctx, move_missing=False):
    """The partner's codes in each copy (n_copies x rows): 30-slot blocks shuffled in time per allocation ('row'),
    per group (whole cells, 'cell') or across all dates (whole dates, 'ts'), or swapped between the allocations of
    each (TS, GROUP) cell ('swap'). A row without a reading stays without one, and the values move only among the
    rows with a reading (choice 1), unless move_missing: then the missing readings move like any value."""
    out = np.full((n_copies, len(v)), MISSING, dtype=np.int8)
    if level in ("cell", "ts"):
        first, items = (ctx["cell_first"], ctx["cell"]) if level == "cell" else (ctx["date_first"], ctx["date"])
        cv = v[first]
        R = np.arange(len(cv)) if move_missing else np.flatnonzero(np.isfinite(cv))
        if level == "cell":
            unit, slot, blk, keys = ctx["cell_group"][R], ctx["cell_slot"][R], ctx["cell_block"][R], ctx["keys_cell"]
        else:
            unit, slot, blk, keys = np.zeros(len(R)), ctx["date_slot"][R], ctx["date_block"][R], ctx["keys_date"]
        for c in range(n_copies):
            cc = np.full(len(cv), np.nan)
            cc[R] = cv[R][block_sources(unit, slot, keys[c][blk])]
            out[c] = code_of(cc[items])
        return out
    R = np.arange(len(v)) if move_missing else np.flatnonzero(np.isfinite(v))
    vr = v[R]
    if level == "row":
        unit, slot, blk = ctx["alloc"][R], ctx["slot"][R], ctx["row_block"][R]
        for c in range(n_copies):
            out[c, R] = code_of(vr[block_sources(unit, slot, ctx["keys_row"][c][blk])])
        return out
    a, cl = ctx["alloc"][R], ctx["cell"][R]                # swap: within each cell, a random order of allocations
    source = np.lexsort((a, cl))
    for c in range(n_copies):
        p = np.empty(len(R), dtype=np.int64)
        p[np.lexsort((ctx["keys_alloc"][c][a], cl))] = source
        out[c, R] = code_of(vr[p])
    return out


def same_half(real, codes):
    """How often a copy keeps a row in the same half as the real partner, over the copies given, and the share it
    would have if the copy were independent (top share squared plus bottom share squared: 0.5 for even halves)."""
    a = []
    for c in codes:
        ok = np.isin(real, (TOP, BOTTOM)) & np.isin(c, (TOP, BOTTOM))
        a.append(np.mean(real[ok] == c[ok]))
    top = np.mean(real[np.isin(real, (TOP, BOTTOM))] == TOP)
    return float(np.mean(a)), float(top ** 2 + (1 - top) ** 2)


# ---------------------------------------------------------------- all tries that share one partner, in one set

def run_partner(y01, third, cross, n_cross, shared, real, copies, tries):
    """The tries that share one partner, in one group set (arrays over the set's rows).

    y01: 1 if target > 0; third, cross: each row's third and cross part (-1 = none); real: the partner's codes;
    copies: the partner's codes in each copy; tries: dicts with form ('top', 'bottom', 'flip'), idx (the
    feature's value index, or for a flip its 3-row flip index) and nu.
    Returns (one dict per try for the real series, the copies' tail edges as an array tries x copies). Each dict
    holds the pair's tail edge and its feature's alone on the rows where the partner has a reading (edge_base)."""
    present = real != MISSING
    lines = []
    for t in tries:
        own = t["idx"][0] if t["form"] == "flip" else t["idx"]           # the feature itself
        b = edge_from(*counts(np.where(present, own, t["nu"]), y01, t["nu"]))
        line = dict(edge_base=np.nan if b is None else b[0], rows_base=0 if b is None else int(b[3].sum()))
        if t["form"] == "flip":
            p = flip_place(t["idx"], t["nu"], real)
        else:
            p = np.where(real == (TOP if t["form"] == "top" else BOTTOM), t["idx"], t["nu"])
        r = edge_from(*counts(p, y01, t["nu"]))
        if r is None:
            lines.append(dict(line, edge=np.nan, rows=0, note="fewer than two buckets"))
            continue
        edge, top, bottom, nb, ub, bkt = r
        rb = np.where(p < t["nu"], bkt[np.minimum(p, t["nu"] - 1)], -1)
        th = part_edges(rb, y01, third, 3, top, bottom)
        cr = part_edges(rb, y01, cross, n_cross, top, bottom)
        thirds_ok, cross_ok = parts_ok(edge, th, cr, shared)
        lines.append(dict(line, edge=edge, rows=int(nb.sum()), top_bucket=top, bottom_bucket=bottom,
                          rows_top=int(nb[top]), rows_bottom=int(nb[bottom]), up_top=ub[top] / nb[top],
                          up_bottom=ub[bottom] / nb[bottom], edge_third1=th[0], edge_third2=th[1], edge_third3=th[2],
                          cross_1=cr[0], cross_2=cr[1], cross_3=cr[2], cross_4=cr[3] if n_cross > 3 else np.nan,
                          thirds_ok=thirds_ok, cross_ok=cross_ok))
    cop = []
    for code in copies:                                    # the same counts, on the half's rows only (faster)
        sub = {"top": np.flatnonzero(code == TOP), "bottom": np.flatnonzero(code == BOTTOM)}
        ysub = {k: y01[v] for k, v in sub.items()}
        row = []
        for t in tries:
            if t["form"] == "flip":
                r = edge_from(*counts(flip_place(t["idx"], t["nu"], code), y01, t["nu"]))
            else:
                r = edge_from(*counts(t["idx"][sub[t["form"]]], ysub[t["form"]], t["nu"]))
            row.append(0.0 if r is None else r[0])
        cop.append(row)
    return lines, np.array(cop, dtype=float).T.reshape(len(tries), -1)


# ---------------------------------------------------------------- the worker side: arrays shared through files

_CACHE = {}
CONTEXT_KEYS = ("alloc", "slot", "cell", "row_block", "cell_first", "cell_group", "cell_slot", "cell_block",
                "date", "date_first", "date_slot", "date_block", "keys_row", "keys_cell", "keys_alloc", "keys_date")


def _load(folder, name):
    key = (folder, name)
    if key not in _CACHE:
        _CACHE[key] = np.load(os.path.join(folder, name + ".npy"), mmap_mode="r")
    return _CACHE[key]


def partner_task(folder, p, level, n_copies, specs, move_missing=False):
    """One task: every try whose partner is column p of partners.npy, in every group set.
    specs: {set: [(form, j, nu), ...]}; j indexes flip_{set}.npy for a flip, else fidx_{set}.npy.
    Returns ({set: run_partner's result}, the copies' same-half share and its level if independent)."""
    ctx = {k: np.asarray(_load(folder, k)) for k in CONTEXT_KEYS}
    v = np.asarray(_load(folder, "partners")[p])
    real = code_of(v)
    codes = copy_codes(v, level, n_copies, ctx, move_missing)
    y_all = np.asarray(_load(folder, "y"))
    out = {}
    for s, spec in specs.items():
        rows = np.asarray(_load(folder, f"rows_{s}"))
        parts = np.asarray(_load(folder, f"parts_{s}"))
        fidx, flips = _load(folder, f"fidx_{s}"), _load(folder, f"flip_{s}")
        tries = [dict(form=form, nu=nu, idx=np.asarray(flips[j] if form == "flip" else fidx[j]))
                 for form, j, nu in spec]
        out[s] = run_partner(y_all[rows], parts[0], parts[1], 4 if s == "all" else 3, s == "all", real[rows],
                             (codes[c][rows] for c in range(n_copies)), tries)
    return out, same_half(real, codes[:min(10, n_copies)])


# ---------------------------------------------------------------- the main run

def third_of(slot):
    out = np.full(len(slot), -1, dtype=np.int8)
    for i, (a, b) in enumerate(THIRDS):
        out[(slot >= a) & (slot <= b)] = i
    return out


def turnover_thirds(X, cell):
    tov = X["MEDIAN_DAILY_TURNOVER"].to_numpy(dtype=float)
    tpct = ft._pct_within(np.where(np.isfinite(tov), tov, np.nan), cell)
    out = np.full(len(X), -1, dtype=np.int8)
    ok = np.isfinite(tpct)
    out[ok] = np.minimum((tpct[ok] * 3).astype(int), 2)
    return out


def sweep_features(alone, voting, s):
    """Every voting family at its column with the largest |tail edge| in set s (4 and 13: the z-score preset)."""
    out = []
    fam = voting["name"].str.split("_k").str[0]
    for f in pd.unique(fam):
        if f in SKIP_FAMILIES:
            continue
        cols = [c for c in voting.loc[fam == f, "name"] if np.isfinite(alone[(s, c)])]
        if cols:
            out.append(max(cols, key=lambda c: abs(alone[(s, c)])))       # the first on a tie
    return out


def main(n_copies=N_COPIES, out=OUT, workers=WORKERS, move_missing=False, alone_all_rows=False, tag=""):
    t0 = clock.time()
    stem = "screen_pairs" + (f"_{tag}" if tag else "")
    dev = sc.load_dev()
    X = dev.X
    N = len(X)
    y01 = dev.y.astype(np.int64)
    group = dev.group
    F, cat = ft.compute_all(X)
    thirds = third_of(X["time"].to_numpy())
    F["f22"], _ = ft.follow_through_blocks(X, dev.target, thirds)      # each third: 22 from the other two
    cell = pd.factorize(dev.date.astype(np.int64) * 10 + group)[0]
    tov_third = turnover_thirds(X, cell)
    voting = cat[cat["role"] == "vote"].reset_index(drop=True)
    cond_cols = cat.loc[cat["role"] == "cond", "name"].tolist() + ["f22"]
    level_of = dict(zip(cat["name"], cat["level"]))
    written = written_tries()
    partner_cols = cond_cols + sorted({w[3] for w in written} - set(cond_cols), key=lambda c: (len(c), c))
    level = {p: "swap" if p in SWAPPED else level_of[p] for p in partner_cols}
    sets = {s: np.flatnonzero(np.ones(N, bool) if s == "all" else group == s) for s in SETS}
    print(f"setup {clock.time() - t0:.0f} s: features, 22 by thirds", flush=True)

    # each voting column alone in each set (all its rows, as in the singles screen), and its value index
    alone, vidx = {}, {}
    for s, rows in sets.items():
        ys = y01[rows]
        for name in voting["name"]:
            idx, nu = value_index(F[name].to_numpy(dtype=float)[rows])
            r = edge_from(*counts(idx, ys, nu))
            alone[(s, name)] = np.nan if r is None else r[0]
            vidx[(s, name)] = (idx, nu)
    sweep_cols = {s: sweep_features(alone, voting, s) for s in SETS}
    flip_cols = sorted({w[2] for w in written if w[4] == "flip"})
    print(f"alone edges {clock.time() - t0:.0f} s; sweep features per set: "
          + ", ".join(f"{s}: {len(c)}" for s, c in sweep_cols.items()), flush=True)
    singles_csv = os.path.join(OUT, "screen_singles.csv")
    if os.path.exists(singles_csv):                       # the alone edges must be the singles screen's
        sg = pd.read_csv(singles_csv)
        diff = [abs(r["edge"] - alone[(s, r["series"])]) for r in sg.to_dict("records")
                for s in [r["group_set"] if r["group_set"] == "all" else int(r["group_set"])]
                if (s, r["series"]) in alone and np.isfinite(r["edge"])]
        print(f"alone edges against screen_singles.csv: {len(diff)} compared, largest difference {max(diff):.2e}",
              flush=True)

    tmp = tempfile.mkdtemp(prefix="screen_pairs_")
    try:
        ctx = make_context(X["ALLOCATION"].to_numpy(), X["time"].to_numpy(), cell, group, dev.date, n_copies, SEED)
        for k in CONTEXT_KEYS:
            np.save(os.path.join(tmp, f"{k}.npy"), ctx[k])
        np.save(os.path.join(tmp, "y.npy"), y01)
        np.save(os.path.join(tmp, "partners.npy"), np.vstack([F[p].to_numpy(dtype=float) for p in partner_cols]))
        feat_pos = {}
        for s, rows in sets.items():
            cols = list(dict.fromkeys(sweep_cols[s] + [w[2] for w in written if w[4] != "flip"]))
            feat_pos[s] = {c: (j, vidx[(s, c)][1]) for j, c in enumerate(cols)}
            np.save(os.path.join(tmp, f"fidx_{s}.npy"), np.vstack([vidx[(s, c)][0] for c in cols]))
            fl = [flip_index(F[c].to_numpy(dtype=float)[rows]) for c in flip_cols]
            feat_pos[s].update({("flip", c): (j, fl[j][1]) for j, c in enumerate(flip_cols)})
            np.save(os.path.join(tmp, f"flip_{s}.npy"), np.stack([f[0] for f in fl]))
            np.save(os.path.join(tmp, f"rows_{s}.npy"), rows)
            np.save(os.path.join(tmp, f"parts_{s}.npy"),
                    np.vstack([thirds[rows], (group[rows] - 1 if s == "all" else tov_third[rows])]).astype(np.int8))
        del vidx

        # the tasks: one per partner, with every try that uses it (written and sweep) in every set
        tasks, labels = [], []
        for i, p in enumerate(partner_cols):
            specs, labs = {}, {}
            for s in SETS:
                lab, spec = [], []
                for w in written:
                    if w[3] == p and np.isfinite(alone[(s, w[2])]):
                        j, nu = feat_pos[s][("flip", w[2]) if w[4] == "flip" else w[2]]
                        lab.append(("written", w[0], w[1], w[2], w[4]))
                        spec.append((w[4], j, nu))
                if p in cond_cols:
                    for c in sweep_cols[s]:
                        j, nu = feat_pos[s][c]
                        for half in HALVES:
                            lab.append(("sweep", None, None, c, half))
                            spec.append((half, j, nu))
                if spec:
                    specs[s], labs[s] = spec, lab
            tasks.append((tmp, i, level[p], n_copies, specs, move_missing))
            labels.append((p, labs))
        order = sorted(range(len(tasks)), key=lambda k: -sum(len(v) for v in tasks[k][4].values()))
        print(f"{len(tasks)} tasks, {sum(len(v) for t in tasks for v in t[4].values()):,} tries, {n_copies} copies, "
              f"{workers} workers ({clock.time() - t0:.0f} s)", flush=True)
        results = [None] * len(tasks)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = {k: pool.submit(partner_task, *tasks[k]) for k in order}
            for n_done, k in enumerate(order, 1):
                results[k] = futs[k].result()
                print(f"  {n_done}/{len(order)} partners done ({partner_cols[k]}), {clock.time() - t0:.0f} s",
                      flush=True)
    finally:
        _CACHE.clear()
        shutil.rmtree(tmp, ignore_errors=True)

    agree = {p: res[1] for (p, _), res in zip(labels, results)}
    share = {p: float(np.isfinite(F[p].to_numpy(dtype=float)).mean()) for p in partner_cols}
    written_t, sweep_t = judge(labels, [r[0] for r in results], alone, sets, agree, level, alone_all_rows)
    os.makedirs(out, exist_ok=True)
    written_t.to_csv(os.path.join(out, f"{stem}_written.csv"), index=False)
    sweep_t.to_csv(os.path.join(out, f"{stem}_sweep.csv"), index=False)
    secs = clock.time() - t0
    choices = dict(move_missing=move_missing, alone_all_rows=alone_all_rows)
    with open(os.path.join(out, f"{stem}_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(written_t, sweep_t, agree, share, level, n_copies, secs, stem, choices))
    print("written pairs passing:", written_t.groupby(written_t["group_set"].astype(str))["passes"].sum().to_dict())
    for col in ("passes", "passes_as_written"):
        print(f"sweep {col}:", sweep_t.groupby(sweep_t["group_set"].astype(str))[col].sum().to_dict())
    print(f"wrote {os.path.join(out, stem + '_report.md')} ({secs / 60:.1f} min)")


# ---------------------------------------------------------------- judging

def judge(labels, results, alone, sets, agree, level, alone_all_rows=False):
    """The written table and the sweep table: gains against the feature alone (on the partner's rows, or on all
    the set's rows if alone_all_rows), copies beaten (the sweep against the best copy over its tries in the set,
    standardized, and raw for the record), the parts tests and the verdicts.
    labels: (partner, {set: [label, ...]}); results: {set: (lines, copy edges)} per partner;
    agree: {partner: (same-half share, its level if independent)}."""
    lines, gains = [], []
    for (p, labs), res in zip(labels, results):
        for s, lab in labs.items():
            real, cop = res[s]
            for (kind, pair, k, col, form), r, ce in zip(lab, real, cop):
                base = alone[(s, col)] if alone_all_rows else r["edge_base"]
                line = dict(kind=kind, group_set=s, pair=pair, k=k, feature=col, partner=p, form=form,
                            partner_null=level[p], partner_copy_same_half=agree[p][0],
                            partner_same_half_if_independent=agree[p][1], set_rows=len(sets[s]),
                            edge_alone_all=alone[(s, col)], **r)
                line["edge_base_partner_rows"], line["edge_base"] = r["edge_base"], base
                ok = np.isfinite(line["edge"]) and np.isfinite(base)
                line["direction"] = "" if not np.isfinite(line["edge"]) else (
                    "momentum" if line["edge"] > 0 else "reversal")
                line["gain"] = abs(line["edge"]) - abs(base) if ok else np.nan
                copy_gain = np.abs(ce) - abs(base) if np.isfinite(base) else np.full(len(ce), np.nan)
                line["own_copies_beaten"] = int(np.sum(line["gain"] > copy_gain)) if ok else 0
                line["own_copy_gain_95"] = float(np.sort(copy_gain)[min(BEAT, len(copy_gain)) - 1])
                lines.append(line)
                gains.append(copy_gain)
    t = pd.DataFrame(lines)
    G = np.vstack(gains)
    n_cop = G.shape[1]
    need = int(np.ceil(BEAT * n_cop / 100))
    for c in ("thirds_ok", "cross_ok"):
        t[c] = t[c].eq(True)                                                  # missing (no edge) is not ok
    if "note" not in t:
        t["note"] = ""
    t["beats_alone"] = t["gain"] > 0
    parts = t["thirds_ok"] & t["cross_ok"] & t["edge"].notna()
    t["copies_beaten"] = t["own_copies_beaten"]
    for c in ("copies_beaten_as_written", "copies_beaten_standardized"):
        t[c] = 0
    t["bar_as_written"] = np.nan
    t["bar_standardized_z"] = np.nan
    with warnings.catch_warnings():                                          # a try without a base has no copies
        warnings.simplefilter("ignore", RuntimeWarning)
        mu = np.nanmean(G, axis=1)
        sd = np.nanstd(G, axis=1, ddof=1)
    sd = np.where(sd > 0, sd, np.nan)                                         # no spread: no standardized gain
    with np.errstate(invalid="ignore", divide="ignore"):
        Z = (G - mu[:, None]) / sd[:, None]
        z_real = (t["gain"].to_numpy() - mu) / sd
    t["gain_z"] = z_real
    for s in SETS:
        m = ((t["kind"] == "sweep") & (t["group_set"].astype(str) == str(s))).to_numpy()
        if not m.any():
            continue
        best = np.nanmax(G[m], axis=0)                                        # each copy's best raw gain
        best_z = np.nanmax(np.where(np.isfinite(Z[m]), Z[m], -np.inf), axis=0)   # each copy's best standardized gain
        g, z = t.loc[m, "gain"].to_numpy(), z_real[m]
        t.loc[m, "copies_beaten_as_written"] = [int(np.sum(x > best)) if np.isfinite(x) else 0 for x in g]
        t.loc[m, "copies_beaten_standardized"] = [int(np.sum(x > best_z)) if np.isfinite(x) else 0 for x in z]
        t.loc[m, "bar_as_written"] = float(np.sort(best)[min(BEAT, n_cop) - 1])
        t.loc[m, "bar_standardized_z"] = float(np.sort(best_z)[min(BEAT, n_cop) - 1])
    sweep = (t["kind"] == "sweep").to_numpy()
    t["passes"] = t["beats_alone"] & (t["copies_beaten"] >= need) & parts                       # written pairs
    t.loc[sweep, "passes"] = (t["beats_alone"] & (t["copies_beaten_standardized"] >= need) & parts)[sweep]
    t["passes_as_written"] = t["beats_alone"] & (t["copies_beaten_as_written"] >= need) & parts  # record only
    t["votes_share"] = t["rows"] / t["set_rows"]
    t["partner_share"] = t["rows_base"] / t["set_rows"]
    w = t[t["kind"] == "written"].copy()
    w["reasoned_direction"] = w["pair"].map(lambda q: REASONS[q][0])
    w["matches_reason"] = w["direction"] == w["reasoned_direction"]
    w["reason"] = w["pair"].map(lambda q: REASONS[q][1])
    common = ["edge_third1", "edge_third2", "edge_third3", "thirds_ok", "cross_1", "cross_2", "cross_3", "cross_4",
              "cross_ok", "rows", "votes_share", "rows_base", "partner_share", "rows_top", "rows_bottom", "up_top",
              "up_bottom", "edge_base_partner_rows", "partner_null", "partner_copy_same_half",
              "partner_same_half_if_independent", "note"]
    keep_w = ["group_set", "pair", "k", "feature", "partner", "form", "edge", "direction", "reasoned_direction",
              "matches_reason", "edge_base", "edge_alone_all", "gain", "beats_alone", "copies_beaten",
              "own_copy_gain_95", "passes"] + common + ["reason"]
    sw = t[t["kind"] == "sweep"].rename(columns={"form": "half"})
    keep_s = ["group_set", "feature", "partner", "half", "edge", "direction", "edge_base", "edge_alone_all", "gain",
              "beats_alone", "own_copies_beaten", "own_copy_gain_95", "gain_z", "copies_beaten_standardized",
              "bar_standardized_z", "passes", "copies_beaten_as_written", "bar_as_written", "passes_as_written"] + common
    return w.reindex(columns=keep_w).reset_index(drop=True), sw.reindex(columns=keep_s).reset_index(drop=True)


# ---------------------------------------------------------------- the report

def pts(x):
    return scr.pts(x)


def report(w, sw, agree, share, level, n_copies, secs, name="screen_pairs", choices=None):
    choices = choices or {}
    cmd = "python screen_pairs.py" + (" --move-missing" if choices.get("move_missing") else "") + (
        " --alone-all-rows" if choices.get("alone_all_rows") else "") + (
        f" --tag {name[len('screen_pairs_'):]}" if name != "screen_pairs" else "")
    alone_txt = ("on all the set's rows (choice 2 off)" if choices.get("alone_all_rows") else
                 "on the rows where the partner has a reading (choice 2; for most partners, every row of the set)")
    copy_txt = ("its missing readings move like any value (choice 1 off)" if choices.get("move_missing") else
                "its missing rows stay in place (choice 1)")
    L = ["# Restart, step 1: the pairs and the sweep (all dev, from day 0)", "",
         "Dev rows only (time 0-2015); the sealed block stays closed. Rules: CLAUDE.md, \"Restart\", step 1, and "
         f"\"Pairs\"; the choices they leave open are in `screen_pairs.py`'s docstring. Made by `{cmd}`.", "",
         "- **Tail edge**: the share of rows going up tomorrow in the top bucket (of 10) minus the bottom bucket, in "
         "points. Positive = momentum, negative = reversal.",
         f"- **Gain** = |tail edge of the pair| minus |tail edge of its feature alone|, {alone_txt}.",
         f"- {n_copies} random copies with the partner shuffled; {copy_txt}. A pair must beat its feature alone "
         "(gain above 0), beat its copies, and pass the singles' thirds and groups (or turnover thirds) tests on its "
         "own tail edge.",
         "- A written pair must beat 95 of its own copies. A sweep try must beat 95 of the copies' best over all the "
         "sweep's tries in its group set, with each try on its own copies' scale first (standardized; Kiran, 10 Dec).",
         f"- Written pairs: {int(w['passes'].sum())} of {len(w)} tries pass. Sweep: {int(sw['passes'].sum())} of "
         f"{len(sw):,} tries pass (on raw gains, kept for the record: {int(sw['passes_as_written'].sum())}).", ""]
    L += ["## Counts by group set", "",
          "| group set | written: pass / tries | sweep: pass / tries | sweep bar (z) |", "| --- | --- | --- | --- |"]
    for s in SETS:
        a = w[w["group_set"].astype(str) == str(s)]
        b = sw[sw["group_set"].astype(str) == str(s)]
        if b.empty:
            continue
        L.append(f"| {s} | {int(a['passes'].sum())} / {len(a)} | {int(b['passes'].sum())} / {len(b)} | "
                 f"{b['bar_standardized_z'].iloc[0]:.2f} |")
    by_partner = sw[sw["passes"]].groupby("partner").size()
    if len(by_partner):
        L += ["", "Passing sweep tries by partner: " + ", ".join(f"{p} {n}" for p, n in by_partner.items()) + "."]
    L += ["", "## Written pairs", "",
          "Each cell: gain in points, copies beaten (of 100), and the pair's direction (m = momentum, r = reversal). "
          "**pass** = beats its feature alone and 95 copies, and passes the thirds and groups tests.", "",
          "| pair | k | reasoned | all | g1 | g2 | g3 | g4 |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (pair, k), part in w.groupby(["pair", "k"], sort=False, dropna=False):
        cells = []
        for s in SETS:
            r = part[part["group_set"].astype(str) == str(s)]
            if r.empty or not np.isfinite(r["gain"].iloc[0]):
                cells.append("-")
                continue
            r = r.iloc[0]
            mark = " **pass**" if r["passes"] else ""
            cells.append(f"{pts(r['gain'])} ({r['copies_beaten']}) {r['direction'][:1]}{mark}")
        kk = "-" if pd.isna(k) else str(int(k))
        L.append(f"| {pair} | {kk} | {REASONS[pair][0][:1]} | " + " | ".join(cells) + " |")
    passing_w = w[w["passes"]]
    if len(passing_w):
        L += ["", "Passing written pairs in full:", "",
              "| pair | k | set | edge | alone | gain | copies | thirds 1-2-3 | groups or turnover thirds | matches reason |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in passing_w.to_dict("records"):
            L.append(_full_line(r, [r["pair"], "-" if pd.isna(r["k"]) else str(int(r["k"])), str(r["group_set"])],
                                r["copies_beaten"]) + f" {'yes' if r['matches_reason'] else 'no'} |")
    L += ["", "## The sweep: passing tries", "",
          "Copies: how many of the 100 copies' best standardized gains over the set's tries it beats."]
    for s in SETS:
        d = sw[(sw["group_set"].astype(str) == str(s))]
        p = d[d["passes"]].sort_values("gain", ascending=False)
        label = "Shared (all groups)" if s == "all" else f"Group {s}"
        L += ["", f"### {label}: {len(p)} of {len(d)}", ""]
        if len(p):
            L += ["| feature | partner | half | edge | alone | gain | copies | thirds 1-2-3 | "
                  + ("groups 1-4" if s == "all" else "turnover thirds") + " |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
            for r in p.to_dict("records"):
                L.append(_full_line(r, [r["feature"], r["partner"], r["half"]], r["copies_beaten_standardized"]))
    L += ["", "## The sweep: largest standardized gains, passing or not", "",
          "| set | feature | partner | half | edge | alone | gain | z | own copies | best-copy (std) | thirds | cross | "
          "alone beaten |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in SETS:
        d = sw[(sw["group_set"].astype(str) == str(s))].sort_values("gain_z", ascending=False).head(6)
        for r in d.to_dict("records"):
            L.append(f"| {s} | {r['feature']} | {r['partner']} | {r['half']} | {pts(r['edge'])} | {pts(r['edge_base'])} | "
                     f"{pts(r['gain'])} | {r['gain_z']:.1f} | {r['own_copies_beaten']} | "
                     f"{r['copies_beaten_standardized']} | {'ok' if r['thirds_ok'] else 'no'} | "
                     f"{'ok' if r['cross_ok'] else 'no'} | {'yes' if r['beats_alone'] else 'no'} |")
    L += ["", "## Partners: how the copies shuffle them", "",
          "Same half: how often a copy keeps a row in the same half as the real partner. If independent: the share "
          "it would have if the copy had nothing to do with the real partner (0.5 for even halves); near 1 the test "
          "cannot work. With a reading: the share of dev rows where the partner has one.", "",
          "| partner | shuffle | same half | if independent | with a reading |", "| --- | --- | --- | --- | --- |"]
    for p, (a, ind) in agree.items():
        shuffle = {"row": "30-slot blocks, per allocation", "cell": "30-slot blocks, per group",
                   "ts": "30-slot blocks of whole dates", "swap": "swapped between allocations of the group"}[level[p]]
        L.append(f"| {p} | {shuffle} | {a:.3f} | {ind:.3f} | {share[p]:.2f} |")
    L += ["", f"Run time: {secs / 60:.1f} min. Files: results/{name}_written.csv, results/{name}_sweep.csv."]
    return "\n".join(L) + "\n"


def _full_line(r, first, beaten):
    th = " / ".join(pts(r[f"edge_third{i}"]) for i in (1, 2, 3))
    n = 4 if str(r["group_set"]) == "all" else 3
    cr = " / ".join(pts(r[f"cross_{i}"]) for i in range(1, n + 1))
    return ("| " + " | ".join(first + [pts(r["edge"]), pts(r["edge_base"]), pts(r["gain"]), str(beaten), th, cr])
            + " |")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--copies", type=int, default=N_COPIES, help="random copies (default 100)")
    ap.add_argument("--out", default=OUT, help="folder for the results (default results/)")
    ap.add_argument("--workers", type=int, default=WORKERS, help="parallel workers (default: physical cores)")
    ap.add_argument("--move-missing", action="store_true", help="choice 1 off: copies move missing readings too")
    ap.add_argument("--alone-all-rows", action="store_true", help="choice 2 off: 'alone' on all the set's rows")
    ap.add_argument("--tag", default="", help="suffix for the output files, e.g. literal")
    a = ap.parse_args()
    main(a.copies, a.out, a.workers, a.move_missing, a.alone_all_rows, a.tag)
