"""Step 2 of the restart, v2 (CLAUDE.md, "Restart", step 2; Kiran 12 Dec): the grid, at each decision of the
development walk-forward, on the 600 slots before it.

    python grid.py      -> results/grid_series.csv, results/grid_copies.csv, results/grid_report.md

Dev rows only (time 0-2015); the embargo and the sealed block are never read (rule 2). Decisions at slots 600, 621,
..., 2007 (68), each on the window of slots d - 600 .. d - 1, with no gap.

The rules are CLAUDE.md's step 2 (v2). Choices it leaves open are marked DEFAULT.
- Grid series, from step 1's results (results/screen_singles.csv, screen_pairs_written.csv, screen_pairs_sweep.csv):
  - a single: a features.py family (f09, f13z, f03b, f27_h2, ...) at all its lookbacks. It enters a unit where at
    least one of its columns goes on (`goes_on`; for 4 and 13 that is the z-score columns).
  - a written pair: the pair (P1-P8) at all its lookbacks, the partner following the feature's lookback as in
    step 1 (screen_pairs.written_tries). It enters a unit where at least one of its lookbacks passes.
  - a sweep try: its feature at the screened lookback, in the conditioner's half, at all the conditioner's
    lookbacks (f06, f14: 3, 5, 10; f25, f26, f31: 3, 5, 10, 20; the others have one column). It enters a unit
    where at least one of its tries passes. Its id is "feature|conditioner_half", e.g. "f12|f14_top".
  - Units: A is "all" (every group); B in group g is "g".
- Values: a single is its column. A pair or sweep try is the feature where the partner is in the half (top: above
  0.5; bottom: below 0.5), missing elsewhere; a flip pair is 0.5 + (x - 0.5) x sign(p - 0.5), as in step 1.
- Cells: lookback x threshold t (0, 0.05, ..., 0.45) x direction. A cell votes on a row where |x - 0.5| > t,
  compared after rounding to 12 decimals: momentum +1 above 0.5 + t and -1 below 0.5 - t, reversal the opposite.
- Own P&L on a date: over the unit's rows (A: every row; B: the group's), the sum of the votes x (+1 if the row went
  up, -1 if not), silent rows 0, divided by the unit's rows. A date where the unit has no rows is not one of its
  dates. Reversal's P&L is minus momentum's.
- Score: the Sharpe (mean / sd with ddof 1, x sqrt(252)) of the own P&L over the unit's dates in the window, silent
  dates counting 0. No score below 10 dates with a vote, or without spread.
- Floor: the lowest score over the 3 x 3 neighbours (lookback x threshold, same direction), cut at the grid's edges
  (DEFAULT: a corner has 4 neighbours, itself included); 1 x 3 without lookbacks. A neighbour with no score fails.
- Gates (a cell survives when all pass): floor >= 1.5 (and, as a second run, >= 1.2); >= 10 dates with a vote;
  the drawdown of the own P&L scaled to 15% a year (x 0.15 / (sd x sqrt(252))), from 0 at the window's start with
  the start counting as a high, under 30% (40% if the cell's Sharpe is 2.5 or more); correlation of the daily
  P&L with always 1's (same unit and dates) under 0.5 (DEFAULT: signed, not absolute).
- Band (4 and 13): a series whose voting feature is 4 or 13 (a single's z-score family, or a sweep try on a z-score
  column) has two shadows, the same series with the pct and with the mm preset. They go through the same grid, and
  a z cell survives only where both shadows' same cell survives (DEFAULT: sweep tries too, as the 8 Dec code did for
  sweep pairs of 4 and 13). Only the z series is reported and votes.
- Net survivor share = (survivors in the dominant direction - in the other) / cells per direction; equal counts
  give no direction and a share of 0. Setting: the dominant direction's survivor with the highest floor (ties: the
  higher Sharpe, then the lower t, then the shorter lookback).
- B needs the group's history: a group whose first slot comes after the window's first slot gets no B line in
  that window (first slots on dev: g3 0, g2 493, g4 533, g1 991).
- Feature 22 (the sweep try f15|f22_top) is measured on the window only: each 200-slot block of the window uses 22
  measured on the window's other two blocks (fix 1, features.follow_through_blocks). Rows outside the window get
  22 measured on the whole window; only a copy reads them (below).
- Random copies, 10 (seed 20), for step 3's luck test: coin flips (Kiran, 12 Dec). A copy keeps the series' values
  and flips its direction at random per 30-slot block (time // 30) at its feature's level: per allocation (row), per
  group (cell) or across dates (ts): x -> 0.5 + s (x - 0.5), s = +1 or -1. A pair's or sweep try's partner is kept
  as it is (22 too). All lookbacks of a series, and its band shadows, share copy c's flips. The copies go through
  the same grid and gates. (Time-shuffled copies, the first run's, kept each allocation's long-run drift.)
- Report: each unit's copy level (the best floor only 5% of copy series reach in a window, pooled over windows:
  the Alpha Plan's A floor, printed, not used), and the share of series with a setting, real and copies.

Output columns (one line per decision, unit, series and copy; _15 and _12 for the two floors):
  decision, slot_lo, slot_hi, unit, series, kind, copy (-1 = real), lookbacks, cells (per direction), dates
  (the unit's dates in the window), best_floor (the highest floor of any cell, either direction; -inf: none);
  per floor: surv_mom, surv_rev, direction, share, k, t, feature_col, partner_col (the setting's columns),
  floor, sharpe, vote_dates, dd, corr, sd_daily (the setting's daily P&L sd in the window, for step 3's stops).
"""
from __future__ import annotations

import os
import time as clock
from dataclasses import dataclass

import numpy as np
import pandas as pd

import features as ft
import scoring as sc
import screen as scr
import screen_pairs as scp

OUT = scr.OUT
T = np.round(np.arange(0, 0.46, 0.05), 2)        # the thresholds 0, 0.05, ..., 0.45
N_T = len(T)
DECIMALS = 12
WINDOW, STEP = 600, 21
DECISIONS = np.arange(600, 2008, STEP)            # 600, 621, ..., 2007
FLOORS = (1.5, 1.2)
TAGS = {1.5: "15", 1.2: "12"}
MIN_VOTE_DATES = 10
VOL_TARGET = 0.15
DD_MAX, DD_MAX_HIGH, HIGH_SHARPE = 0.30, 0.40, 2.5
CORR_MAX = 0.5
N_COPIES, SEED = 10, 20
ANNUAL = sc.ANNUAL
UNITS = ("all", "1", "2", "3", "4")
BAND = {"f04z": ("f04pct", "f04mm"), "f13z": ("f13pct", "f13mm")}
COND_KS = {"f06": ft.KS_VOL, "f14": ft.KS_VOL, "f25": ft.KS, "f26": ft.KS, "f31": ft.KS}
BLOCK_SLOTS = 200
VAR_MIN = 1e-20                                   # no spread below this


# ---------------------------------------------------------------- the series

@dataclass
class GridSeries:
    sid: str                    # f09, P4, f12|f14_top, ...
    kind: str                   # single, written, sweep
    units: tuple                # the units it entered ("all", "1", ...)
    ks: tuple                   # its lookbacks (None: no lookback)
    feature: tuple              # the feature column at each lookback
    partner: tuple              # the partner column at each lookback (None for a single)
    form: str | None = None     # top, bottom or flip (None for a single)
    shadows: tuple = ()         # a z series' pct and mm shadows (GridSeries)

    @property
    def uses_22(self):
        return any(p == "f22" for p in self.partner)

    def columns(self):
        return [c for c in self.feature + self.partner if c is not None]


def family_of(name):
    return name.split("_k")[0]


def _units(values):
    s = {str(v) for v in values}
    return tuple(u for u in UNITS if u in s)


def _family_columns(cat, fam):
    c = cat[cat["family"] == fam].copy()
    c["kk"] = c["k"].astype("float").fillna(-1)
    c = c.sort_values("kk")
    return tuple(None if pd.isna(k) else int(k) for k in c["k"]), tuple(c["name"])


def _band_shadows(s, cat):
    """The pct and mm shadows of a series whose voting feature is 4 or 13 (z-score)."""
    out = []
    for fam_z, others in BAND.items():
        for other in others:
            if s.kind == "single" and s.sid == fam_z:
                ks, cols = _family_columns(cat, other)
                if ks != s.ks:
                    raise ValueError(f"the presets of {fam_z} do not share lookbacks")
                out.append(GridSeries(other, "shadow", s.units, ks, cols, (None,) * len(ks)))
            elif s.kind == "sweep" and family_of(s.feature[0]) == fam_z:
                col = s.feature[0].replace(fam_z, other, 1)
                out.append(GridSeries(s.sid.replace(fam_z, other, 1), "shadow", s.units, s.ks,
                                      (col,) * len(s.ks), s.partner, s.form))
    return tuple(out)


def step1_series(singles, written, sweep, cat):
    """The grid series from step 1's tables (see the docstring). Returns a list of GridSeries."""
    out = []
    on = singles[singles["goes_on"].astype(bool)]
    fams = on["series"].map(family_of)
    for fam in pd.unique(fams):
        units = _units(on.loc[fams == fam, "group_set"])
        ks, cols = _family_columns(cat, fam)
        out.append(GridSeries(fam, "single", units, ks, cols, (None,) * len(ks)))
    tries = scp.written_tries()
    w = written[written["passes"].astype(bool)]
    for pair in pd.unique(w["pair"]):
        t = [x for x in tries if x[0] == pair]
        out.append(GridSeries(pair, "written", _units(w.loc[w["pair"] == pair, "group_set"]),
                              tuple(x[1] for x in t), tuple(x[2] for x in t), tuple(x[3] for x in t), t[0][4]))
    p = sweep[sweep["passes"].astype(bool)].copy()
    p["sid"] = p["feature"] + "|" + p["partner"].map(family_of) + "_" + p["half"]
    for sid in pd.unique(p["sid"]):
        part = p[p["sid"] == sid]
        feat, cfam, half = part["feature"].iloc[0], family_of(part["partner"].iloc[0]), part["half"].iloc[0]
        ks = COND_KS.get(cfam, (None,))
        partners = tuple(cfam if k is None else f"{cfam}_k{k}" for k in ks)
        if not set(part["partner"]) <= set(partners):
            raise ValueError(f"{sid}: partner columns {set(part['partner'])} not in {partners}")
        out.append(GridSeries(sid, "sweep", _units(part["group_set"]), ks, (feat,) * len(ks), partners, half))
    for i, s in enumerate(out):
        sh = _band_shadows(s, cat)
        if sh:
            out[i] = GridSeries(s.sid, s.kind, s.units, s.ks, s.feature, s.partner, s.form, sh)
    return out


def combine(x, p, form):
    """A pair's values: x where p is in the half (top: above 0.5; bottom: below), or x flipped by p's side."""
    with np.errstate(invalid="ignore"):
        if form == "top":
            return np.where(p > 0.5, x, np.nan)
        if form == "bottom":
            return np.where(p < 0.5, x, np.nan)
        if form == "flip":
            return 0.5 + (x - 0.5) * np.sign(p - 0.5)
    raise ValueError(f"unknown form {form!r}")


class Source:
    """A series' values: the real ones (c None), or copy c's: the feature flipped by signs[its level][c], the
    partner kept."""

    def __init__(self, cols, level, signs=None, c=None):
        self.cols, self.level, self.signs, self.c = cols, level, signs, c

    def values(self, s, i):
        x = self.cols[s.feature[i]]
        if self.c is not None:
            x = 0.5 + self.signs[self.level[s.feature[i]]][self.c] * (x - 0.5)
        return x if s.partner[i] is None else combine(x, self.cols[s.partner[i]], s.form)


def flip_signs(alloc, group, slot, n_copies=N_COPIES, seed=SEED, block=scr.BLOCK):
    """Each copy's random sign (+1 or -1) on each row, one per 30-slot block at each level: per allocation (row), per
    group (cell) and across dates (ts). Arrays (n_copies, rows) of int8."""
    rng = np.random.default_rng(seed)
    alloc = pd.factorize(np.asarray(alloc))[0].astype(np.int64)
    blk = np.asarray(slot, dtype=np.int64) // block
    out = {}
    for lv, key in (("row", alloc * 100_000 + blk), ("cell", np.asarray(group, dtype=np.int64) * 100_000 + blk),
                    ("ts", blk)):
        u, inv = np.unique(key, return_inverse=True)
        out[lv] = np.where(rng.random((n_copies, len(u))) < 0.5, -1, 1).astype(np.int8)[:, inv]
    return out


# ---------------------------------------------------------------- dates, units and windows

class Frame:
    """What the grid needs about the rows and dates: each row's date, group and bet (+1 up, -1 not), each unit's
    rows and always 1's P&L per date, and each decision's window (date positions lo .. hi - 1)."""

    def __init__(self, date, group, y, date_time, decisions=DECISIONS, window=WINDOW):
        self.date = np.asarray(date, dtype=np.int64)
        self.group = np.asarray(group, dtype=np.int64)
        self.date_time = np.asarray(date_time, dtype=np.int64)
        if np.any(np.diff(self.date_time) < 0):
            raise ValueError("dates must be sorted by time")
        self.n_dates = len(self.date_time)
        self.dg = self.date * 4 + (self.group - 1)
        y = np.asarray(y, dtype=np.int64)
        self.bet = (2 * y - 1).astype(np.float64)
        n = np.bincount(self.dg, minlength=4 * self.n_dates).reshape(self.n_dates, 4).astype(float)
        up = np.bincount(self.dg, weights=y, minlength=4 * self.n_dates).reshape(self.n_dates, 4)
        self.rows = {"all": n.sum(axis=1), **{str(g): n[:, g - 1] for g in (1, 2, 3, 4)}}
        ups = {"all": up.sum(axis=1), **{str(g): up[:, g - 1] for g in (1, 2, 3, 4)}}
        self.has = {u: self.rows[u] > 0 for u in UNITS}
        with np.errstate(invalid="ignore", divide="ignore"):
            self.always1 = {u: np.where(self.has[u], (2 * ups[u] - self.rows[u]) / self.rows[u], 0.0) for u in UNITS}
        self.decisions = np.asarray(decisions, dtype=np.int64)
        self.window = window
        self.lo = np.searchsorted(self.date_time, self.decisions - window, "left")
        self.hi = np.searchsorted(self.date_time, self.decisions, "left")
        slot_of_row = self.date_time[self.date]
        self.first_slot = {str(g): int(slot_of_row[self.group == g].min()) if np.any(self.group == g) else None
                           for g in (1, 2, 3, 4)}
        self.active = {"all": np.ones(len(self.decisions), dtype=bool)}
        for g in ("1", "2", "3", "4"):
            f = self.first_slot[g]
            self.active[g] = np.zeros(len(self.decisions), bool) if f is None else f <= self.decisions - window
        self._unit_sums = {u: (cum0(self.has[u].astype(float)), cum0(self.always1[u]),
                               cum0(self.always1[u] ** 2)) for u in UNITS}

    def windows_for(self, unit):
        return np.flatnonzero(self.active[unit])


def cum0(a):
    """Cumulative sums along the last axis with a leading 0, so a window's sum is Q[..., hi] - Q[..., lo]."""
    a = np.asarray(a, dtype=float)
    return np.concatenate([np.zeros(a.shape[:-1] + (1,)), np.cumsum(a, axis=-1)], axis=-1)


# ---------------------------------------------------------------- one column: sums per date, group and threshold

def threshold_sums(fr, x):
    """For each date, group and threshold t: S = the sum over the rows that vote at t (|x - 0.5| > t) of
    sign(x - 0.5) x bet, and C = the rows that vote. Arrays of shape (dates, 4, N_T)."""
    x = np.asarray(x, dtype=float)
    ok = np.isfinite(x)
    d = np.where(ok, x - 0.5, 0.0)
    m = np.searchsorted(T, np.round(np.abs(d), DECIMALS), "left")        # thresholds strictly below |d|
    m[~ok] = 0
    key = fr.dg * (N_T + 1) + m
    nb = fr.n_dates * 4 * (N_T + 1)
    sums = np.bincount(key, weights=np.sign(d) * fr.bet, minlength=nb).reshape(fr.n_dates, 4, N_T + 1)
    cnt = np.bincount(key, minlength=nb).reshape(fr.n_dates, 4, N_T + 1)
    S = np.cumsum(sums[:, :, ::-1], axis=2)[:, :, ::-1][:, :, 1:]       # threshold j: the rows with m > j
    C = np.cumsum(cnt[:, :, ::-1], axis=2)[:, :, ::-1][:, :, 1:]
    return S, C


def unit_pnl(fr, S, C, unit):
    """The momentum cells' own P&L and whether they voted, per threshold and date: arrays (N_T, dates)."""
    if unit == "all":
        s, c = S.sum(axis=1), C.sum(axis=1)
    else:
        g = int(unit) - 1
        s, c = S[:, g], C[:, g]
    n = fr.rows[unit]
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.where(n[:, None] > 0, s / n[:, None], 0.0)
    return p.T, (c > 0).T


# ---------------------------------------------------------------- the grid of one series in one unit

def window_stats(fr, unit, P, V, windows):
    """Per cell (lookbacks x thresholds) and window: the momentum Sharpe, dates with a vote, the daily sd, the
    correlation with always 1, and whether there is a score. P, V: (lookbacks, N_T, dates)."""
    lo, hi = fr.lo[windows], fr.hi[windows]
    Hn, Ha, Ha2 = fr._unit_sums[unit]
    a1 = fr.always1[unit]
    n = Hn[hi] - Hn[lo]
    sa, sa2 = Ha[hi] - Ha[lo], Ha2[hi] - Ha2[lo]
    Q1, Q2, Qa, Qv = cum0(P), cum0(P * P), cum0(P * a1), cum0(V)
    s1 = Q1[..., hi] - Q1[..., lo]
    s2 = Q2[..., hi] - Q2[..., lo]
    spa = Qa[..., hi] - Qa[..., lo]
    votes = np.rint(Qv[..., hi] - Qv[..., lo]).astype(np.int64)
    with np.errstate(invalid="ignore", divide="ignore"):
        var = (s2 - s1 * s1 / n) / (n - 1)
        var_a = (sa2 - sa * sa / n) / (n - 1)
        sd = np.sqrt(np.maximum(var, 0))
        sharpe = (s1 / n) / sd * np.sqrt(ANNUAL)
        corr = ((spa - s1 * sa / n) / (n - 1)) / (sd * np.sqrt(var_a))
    valid = (votes >= MIN_VOTE_DATES) & (var > VAR_MIN) & (n >= 2)
    return dict(sharpe=np.where(valid, sharpe, np.nan), votes=votes, sd=sd, corr=corr, valid=valid,
                dates=n.astype(np.int64))


def floor3(score):
    """Each cell's lowest score over its 3 x 3 neighbours (axis 0 lookback, axis 1 threshold), cut at the edges.
    A score of -inf (no score) fails every floor it is in."""
    def min3(a, axis):
        pad = [(0, 0)] * a.ndim
        pad[axis] = (1, 1)
        b = np.pad(a, pad, constant_values=np.inf)
        k = a.shape[axis]
        sl = lambda s: tuple(slice(s, s + k) if i == axis else slice(None) for i in range(a.ndim))
        return np.minimum(np.minimum(b[sl(0)], b[sl(1)]), b[sl(2)])
    return min3(min3(np.asarray(score, dtype=float), 1), 0)


def max_drawdown(p):
    """The deepest fall of the cumulative sum of p (last axis) below its running high, the start (0) counting as a
    high."""
    cum = np.cumsum(p, axis=-1)
    high = np.maximum.accumulate(np.maximum(cum, 0.0), axis=-1)
    return np.max(high - cum, axis=-1)


def grid_unit(fr, unit, P, V, windows):
    """The grid of one series in one unit at the given windows. Returns a dict of arrays (lookbacks, N_T, windows):
    sharpe (momentum), votes, sd, corr (momentum), valid, floor[+1 / -1], dd[+1 / -1] (scaled to 15% a year; NaN
    where not needed: no score or floor below the lower bar) and surv[F][+1 / -1] for each floor F; and dates per
    window."""
    st = window_stats(fr, unit, P, V, windows)
    valid, sh = st["valid"], st["sharpe"]
    score = {+1: np.where(valid, sh, -np.inf), -1: np.where(valid, -sh, -np.inf)}
    floor = {d: floor3(score[d]) for d in (+1, -1)}
    corr = {+1: st["corr"], -1: -st["corr"]}
    need = {d: valid & (floor[d] >= min(FLOORS)) for d in (+1, -1)}
    dd = {d: np.full(sh.shape, np.nan) for d in (+1, -1)}
    with np.errstate(invalid="ignore", divide="ignore"):
        scale = VOL_TARGET / (st["sd"] * np.sqrt(ANNUAL))
    for w_i, w in enumerate(windows):
        for d in (+1, -1):
            cells = np.argwhere(need[d][:, :, w_i])
            if len(cells) == 0:
                continue
            path = d * P[cells[:, 0], cells[:, 1], fr.lo[w]:fr.hi[w]]
            dd[d][cells[:, 0], cells[:, 1], w_i] = max_drawdown(path) * scale[cells[:, 0], cells[:, 1], w_i]
    surv = {}
    for F in FLOORS:
        surv[F] = {}
        for d in (+1, -1):
            cap = np.where(score[d] >= HIGH_SHARPE, DD_MAX_HIGH, DD_MAX)
            with np.errstate(invalid="ignore"):
                surv[F][d] = (valid & (floor[d] >= F) & (st["votes"] >= MIN_VOTE_DATES) & (dd[d] < cap)
                              & (corr[d] < CORR_MAX))
    return dict(sharpe=sh, votes=st["votes"], sd=st["sd"], corr=st["corr"], valid=valid, floor=floor, dd=dd,
                surv=surv, dates=st["dates"])


def apply_band(g, shadows):
    """A z cell survives only where both shadows' same cell survives (3 in a band)."""
    for F in FLOORS:
        for d in (+1, -1):
            for s in shadows:
                g["surv"][F][d] = g["surv"][F][d] & s["surv"][F][d]
    return g


# ---------------------------------------------------------------- share, setting and output lines

def pick_setting(g, F, w_i):
    """For window w_i at floor F: (survivors momentum, reversal, dominant direction, share, setting cell (i, j) or
    None)."""
    n_mom = int(g["surv"][F][+1][:, :, w_i].sum())
    n_rev = int(g["surv"][F][-1][:, :, w_i].sum())
    per_dir = g["sharpe"].shape[0] * g["sharpe"].shape[1]
    if n_mom == n_rev:
        return n_mom, n_rev, 0, 0.0, None
    d = +1 if n_mom > n_rev else -1
    share = abs(n_mom - n_rev) / per_dir
    cells = np.argwhere(g["surv"][F][d][:, :, w_i])
    fl = g["floor"][d][cells[:, 0], cells[:, 1], w_i]
    sh = d * g["sharpe"][cells[:, 0], cells[:, 1], w_i]
    best = np.lexsort((cells[:, 0], cells[:, 1], -sh, -fl))[0]
    return n_mom, n_rev, d, share, (int(cells[best, 0]), int(cells[best, 1]))


def series_lines(s, unit, g, windows, fr, copy=-1):
    """One output line per window."""
    lines = []
    per_dir = len(s.ks) * N_T
    for w_i, w in enumerate(windows):
        d0 = int(fr.decisions[w])
        best = max(np.max(g["floor"][+1][:, :, w_i]), np.max(g["floor"][-1][:, :, w_i]))
        line = dict(decision=d0, slot_lo=d0 - fr.window, slot_hi=d0 - 1, unit=unit, series=s.sid, kind=s.kind,
                    copy=copy, lookbacks=len(s.ks), cells=per_dir, dates=int(g["dates"][w_i]), best_floor=best)
        for F in FLOORS:
            tag = TAGS[F]
            n_mom, n_rev, d, share, cell = pick_setting(g, F, w_i)
            line.update({f"surv_mom_{tag}": n_mom, f"surv_rev_{tag}": n_rev,
                         f"direction_{tag}": {1: "momentum", -1: "reversal", 0: ""}[d], f"share_{tag}": share})
            if cell is None:
                line.update({f"{c}_{tag}": np.nan for c in ("k", "t", "floor", "sharpe", "vote_dates", "dd", "corr",
                                                            "sd_daily")})
                line.update({f"feature_col_{tag}": "", f"partner_col_{tag}": ""})
                continue
            i, j = cell
            line.update({f"k_{tag}": np.nan if s.ks[i] is None else s.ks[i], f"t_{tag}": float(T[j]),
                         f"feature_col_{tag}": s.feature[i], f"partner_col_{tag}": s.partner[i] or "",
                         f"floor_{tag}": g["floor"][d][i, j, w_i], f"sharpe_{tag}": d * g["sharpe"][i, j, w_i],
                         f"vote_dates_{tag}": int(g["votes"][i, j, w_i]), f"dd_{tag}": g["dd"][d][i, j, w_i],
                         f"corr_{tag}": d * g["corr"][i, j, w_i], f"sd_daily_{tag}": g["sd"][i, j, w_i]})
        lines.append(line)
    return lines


def run_series(fr, s, src, windows_by_unit, copy=-1):
    """The grid of one series (and its band shadows) from one source, in every unit it entered. windows_by_unit:
    {unit: window indices}."""
    sums = [threshold_sums(fr, src.values(s, i)) for i in range(len(s.ks))]
    shadow_sums = [[threshold_sums(fr, src.values(h, i)) for i in range(len(h.ks))] for h in s.shadows]
    lines = []
    for unit in s.units:
        windows = windows_by_unit[unit]
        if len(windows) == 0:
            continue
        g = _grid_from_sums(fr, unit, sums, windows)
        if s.shadows:
            g = apply_band(g, [_grid_from_sums(fr, unit, hs, windows) for hs in shadow_sums])
        lines += series_lines(s, unit, g, windows, fr, copy)
    return lines


def _grid_from_sums(fr, unit, sums, windows):
    pv = [unit_pnl(fr, S, C, unit) for S, C in sums]
    P = np.stack([p for p, _ in pv])
    V = np.stack([v for _, v in pv])
    return grid_unit(fr, unit, P, V, windows)


# ---------------------------------------------------------------- the report

def copy_level(best, q=95):
    """The best floor only (100 - q)% of copy series reach in a window; -inf (no floor) counts as the lowest."""
    b = np.asarray(best, dtype=float)
    if len(b) == 0:
        return np.nan
    return float(np.percentile(np.where(np.isfinite(b), b, -1e9), q))


def fmt(x, nd=2):
    return "-" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def report(real, cop, series, fr, secs):
    L = ["# Restart, step 2: the grid (v2) on dev", "",
         "Dev rows only (time 0-2015); the sealed block stays closed. Rules: CLAUDE.md, \"Restart\", step 2 (v2); the "
         "choices it leaves open are in `grid.py`'s docstring. Made by `python grid.py`.", "",
         f"- {len(fr.decisions)} decisions (slots {fr.decisions[0]}-{fr.decisions[-1]}, every {STEP}), each on the "
         f"{fr.window} slots before it. B in a group starts once the group is there for the whole window: "
         + ", ".join(f"g{g} {int(fr.active[g].sum())} windows" for g in ("1", "2", "3", "4")) + ".",
         "- A cell survives when its floor (lowest Sharpe of its 3 x 3 neighbours) is at least the bar, it has 10 "
         "dates with a vote, its drawdown at 15% a year is under 30% (40% at Sharpe 2.5+), and its correlation with "
         "always 1 is under 0.5. Two bars, 1.5 and 1.2, side by side.",
         "- Share = (survivors in the dominant direction - in the other) / cells per direction. A series has a "
         "setting when its share is above 0.",
         f"- {N_COPIES} random copies of every series (coin flips: its direction flipped at random per 30-slot block "
         "at its feature's level; the partner kept), through the same grid.", ""]
    L += ["## Series", "", "| unit | singles | written pairs | sweep tries | all |", "| --- | --- | --- | --- | --- |"]
    for u in UNITS:
        kinds = [s.kind for s in series if u in s.units]
        L.append(f"| {u} | {kinds.count('single')} | {kinds.count('written')} | {kinds.count('sweep')} | "
                 f"{len(kinds)} |")
    L += ["", "## Settings, real against copies", "",
          "Real: the share of series-windows with a setting, and series with a setting per window (median). Copies: "
          "the share of copy series-windows with a setting. Copy level: the best floor only 5% of copy "
          "series reach in a window (the Alpha Plan's A floor; printed, not used). Real median best floor: the "
          "median over series-windows of a series' highest floor.", "",
          "| unit | windows | series | bar | real: with a setting | real: per window | copies: with a setting | "
          "copy level | real median best floor |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for u in UNITS:
        r, c = real[real["unit"] == u], cop[cop["unit"] == u]
        if r.empty:
            continue
        lvl = copy_level(c["best_floor"])
        med = float(np.median(np.where(np.isfinite(r["best_floor"]), r["best_floor"], -1e9)))
        for F in FLOORS:
            tag = TAGS[F]
            per_w = r.groupby("decision")[f"share_{tag}"].apply(lambda x: int((x > 0).sum()))
            L.append(f"| {u} | {r['decision'].nunique()} | {r['series'].nunique()} | {F} | "
                     f"{(r[f'share_{tag}'] > 0).mean():.1%} | {int(per_w.median())} | "
                     f"{(c[f'share_{tag}'] > 0).mean():.1%} | {fmt(lvl)} | {fmt(med) if med > -1e8 else '-'} |")
    for F in FLOORS:
        tag = TAGS[F]
        L += ["", f"## Bar {F}: the series most often in a unit's top 5 by share", "",
              "Top 5: the window's five highest shares above 0 (ties: the higher floor). Setting: the most common "
              "direction, lookback and t among its settings.", "",
              "| unit | series | windows in top 5 | windows with a setting | median share | median floor | setting |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
        for u in UNITS:
            r = real[(real["unit"] == u) & (real[f"share_{tag}"] > 0)].copy()
            if r.empty:
                L.append(f"| {u} | none | | | | | |")
                continue
            r = r.sort_values(["decision", f"share_{tag}", f"floor_{tag}"], ascending=[True, False, False])
            top = r.groupby("decision").head(5)
            counts = top["series"].value_counts().head(8)
            for sid, n in counts.items():
                a = r[r["series"] == sid]
                common = a.groupby([f"direction_{tag}", f"k_{tag}", f"t_{tag}"], dropna=False).size().idxmax()
                k = "-" if pd.isna(common[1]) else str(int(common[1]))
                L.append(f"| {u} | {sid} | {n} | {len(a)} | {a[f'share_{tag}'].median():.2f} | "
                         f"{a[f'floor_{tag}'].median():.2f} | {common[0][:3]}, k {k}, t {common[2]:.2f} |")
    L += ["", "## Over time: series with a setting per window (median), by third of the decisions", "",
          "| unit | bar | decisions 1-23 | 24-46 | 47-68 |", "| --- | --- | --- | --- | --- |"]
    thirds = np.array_split(fr.decisions, 3)
    for u in UNITS:
        r = real[real["unit"] == u]
        if r.empty:
            continue
        for F in FLOORS:
            tag = TAGS[F]
            cells = []
            for part in thirds:
                x = r[r["decision"].isin(part)]
                cells.append("-" if x.empty else
                             str(int(x.groupby("decision")[f"share_{tag}"].apply(lambda v: int((v > 0).sum())).median())))
            L.append(f"| {u} | {F} | " + " | ".join(cells) + " |")
    L += ["", f"Run time: {secs / 60:.1f} min. Files: results/grid_series.csv (real), results/grid_copies.csv "
          f"({N_COPIES} copies)."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- the main run

def f22_for_decision(X, target, slot, d, window=WINDOW):
    """Feature 22 for decision d: each 200-slot block of the window from the window's other two blocks (fix 1);
    rows outside the window from the whole window. Reads the window's targets only."""
    inside = (slot >= d - window) & (slot < d)
    block = np.where(inside, (slot - (d - window)) // BLOCK_SLOTS, -1)
    return ft.follow_through_blocks(X, target, block)[0]


def main(n_copies=N_COPIES, out=OUT):
    t0 = clock.time()
    dev = sc.load_dev()
    X = dev.X
    slot = X["time"].to_numpy()
    F, cat = ft.compute_all(X)
    singles = pd.read_csv(os.path.join(OUT, "screen_singles.csv"))
    written = pd.read_csv(os.path.join(OUT, "screen_pairs_written.csv"))
    sweep = pd.read_csv(os.path.join(OUT, "screen_pairs_sweep.csv"))
    series = step1_series(singles, written, sweep, cat)
    names = sorted({c for s in series for h in (s,) + s.shadows for c in h.columns() if c != "f22"})
    cols = {n: F[n].to_numpy(dtype=float) for n in names}
    del F
    level = dict(zip(cat["name"], cat["level"]))
    level["f22"] = "row"
    fr = Frame(dev.date, dev.group, dev.y, dev.dates["time"].to_numpy())
    signs = flip_signs(X["ALLOCATION"].to_numpy(), dev.group, slot, n_copies, SEED)
    sources = [Source(cols, level)] + [Source(cols, level, signs, c) for c in range(n_copies)]
    print(f"setup {clock.time() - t0:.0f} s: {len(series)} series, {len(names)} columns, {n_copies} copies; "
          + ", ".join(f"{u}: {sum(u in s.units for s in series)}" for u in UNITS), flush=True)

    lines = []
    windows = {u: fr.windows_for(u) for u in UNITS}
    static = [s for s in series if not s.uses_22]
    for n_done, s in enumerate(static, 1):
        for c, src in enumerate(sources):
            lines += run_series(fr, s, src, windows, copy=c - 1)
        if n_done % 10 == 0 or n_done == len(static):
            print(f"  {n_done}/{len(static)} series, {clock.time() - t0:.0f} s", flush=True)
    live = [s for s in series if s.uses_22]
    for w, d in enumerate(fr.decisions):
        cols["f22"] = f22_for_decision(X, dev.target, slot, d)
        for s in live:
            wins = {u: (np.array([w]) if fr.active[u][w] else np.array([], dtype=np.int64)) for u in UNITS}
            for c, src in enumerate(sources):
                lines += run_series(fr, s, src, wins, copy=c - 1)
        if (w + 1) % 17 == 0:
            print(f"  22 series: {w + 1}/{len(fr.decisions)} decisions, {clock.time() - t0:.0f} s", flush=True)

    t = pd.DataFrame(lines).sort_values(["copy", "decision", "unit", "series"], kind="stable")
    real, cop = t[t["copy"] < 0].reset_index(drop=True), t[t["copy"] >= 0].reset_index(drop=True)
    os.makedirs(out, exist_ok=True)
    real.to_csv(os.path.join(out, "grid_series.csv"), index=False, float_format="%.6g")
    cop.to_csv(os.path.join(out, "grid_copies.csv"), index=False, float_format="%.6g")
    secs = clock.time() - t0
    with open(os.path.join(out, "grid_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(real, cop, series, fr, secs))
    for F in FLOORS:
        tag = TAGS[F]
        r = real.assign(on=real[f"share_{tag}"] > 0).groupby("unit")["on"].mean()
        c = cop.assign(on=cop[f"share_{tag}"] > 0).groupby("unit")["on"].mean()
        print(f"bar {F}: series-windows with a setting, real / copies: "
              + ", ".join(f"{u} {r.get(u, np.nan):.1%} / {c.get(u, np.nan):.1%}" for u in UNITS))
    print("copy level: " + ", ".join(f"{u} {fmt(copy_level(cop.loc[cop['unit'] == u, 'best_floor']))}" for u in UNITS))
    print(f"wrote {os.path.join(out, 'grid_report.md')} ({secs / 60:.1f} min)")


if __name__ == "__main__":
    main()
