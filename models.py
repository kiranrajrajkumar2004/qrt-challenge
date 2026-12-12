"""The models (CLAUDE.md, "Restart", "The models"; Kiran, 12 Dec): four models beside the books, on the development
walk-forward, with the dev exam and the decay check.

    python models.py   -> results/models_tries.csv (the try log), results/models_exam.csv, results/models_daily.csv,
                          results/models_decay.csv, results/models_fits.csv, results/models_report.md

Dev rows only (slots 0-2015): nothing here reads the sealed block (rule 2). Graded on slots 600-2015.

The question: for each row, will tomorrow go the way of today's move? s = +1 where RET_1 > 0, -1 where RET_1 < 0, and
+1 where it is flat or missing, as in the books. The label is 1 where sign(RET_1)'s call was right. A model gives P(yes);
the call is sign(RET_1) where P >= 0.5 and the opposite where P < 0.5.

Inputs (the trees get all 48 columns, in INPUTS order; the ridge gets S and T; the hierarchical model S):
- S: size = 23 turned (0.5 + |f23 - 0.5|); days 2-5 = Phi(mean(RET_2..RET_5) / sd(RET_1..RET_20) x sqrt(4)), turned;
  the group's move = f01 turned; s.
- T, from the training window: ft22 = 22's pulled correlation (features.follow_through's value, not its rank); drift =
  the share of the allocation's window rows with target > 0, pulled toward its group's share with 600 rows, then turned.
  Fix 1: the window's slots are cut into three equal blocks; each block's rows get T measured on the other two; rows
  called after the decision get T measured on the whole window.
- F: the 42 columns of F_NAMES: voting features turned, conditioners as they are, GROUP as four yes/no columns.
- Turning: x becomes 0.5 + s x (x - 0.5).

Windows: "600" = slots d - 600 .. d - 1; "all" = slots 0 .. d - 1; at each decision d = 600, 621, ..., 2007. Each fit
calls the slots d .. d + 20 (up to 2015). A group gets model calls at d only when d minus its first dev slot is at least
600; its rows otherwise keep sign(RET_1). Training uses every window row, late groups' rows included.

Models and their three settings (the written one in the middle; the other two give the floor):
- ridge: S and T standardized, one set of numbers for every allocation; penalty 100, 1,000, 10,000; the constant is
  not penalized.
- hier: the hierarchical model on S; the spread x 0.5, x 1, x 2.
- lgbm, xgb: S, T and F; 100, 200, 400 rounds; seeds 0, 1 and 2, with probabilities averaged.

Choices CLAUDE.md leaves open (DEFAULT):
- Linear models' missing readings: 0.5 for a 0-1 value, and 0 for ft22, a correlation, whose "no lean" is 0. (ft22 can
  only be missing where its group has no rows in the measuring blocks: a late group's training rows at early decisions.)
- Ridge: the label on the six columns, each standardized by the window's mean and sd (ddof 0); a column with no spread
  in the window is left out. It minimizes sum (y - a - Zb)^2 + penalty x |b|^2.
- Hierarchical: the terms are 1, s, size - 0.5 and days 2-5 - 0.5 per allocation, and group move - 0.5 per group (0.5
  is no lean; s is +1 or -1). The group's numbers: one least-squares fit of all five terms on the group's window rows
  (at least 20). An allocation's own numbers: least squares of (label - the group's group-move number x (group move -
  0.5)) on its four terms, over its own window rows; noise^2 = sigma^2 x the diagonal of (X'X)^-1, sigma^2 = RSS / (n -
  4). An allocation needs 20 window rows and a well-posed fit (condition number of X'X below 1e10); otherwise, or with
  no window rows, it takes its group's numbers. Spread^2 per group and term = the variance (ddof 1) of the own numbers
  across the group's allocations with a fit, minus their mean noise^2, at least 0 (0 with fewer than 2 such
  allocations). The kept share is spread^2 / (spread^2 + noise^2). "Halved and doubled" scales the spread, so spread^2
  x 0.25 and x 4.
- Trees: lightgbm's seed sets all its seeds (bagging, feature fraction, data sampling), with deterministic row-wise
  histograms; xgboost gets the seed and a fixed thread count. One 400-round fit per seed gives all three settings: its
  first 100 and 200 trees are the 100- and 200-round fits (test_models.py checks this for both libraries).
- 22 in T follows features.follow_through: Pearson on raw values, at least 3 rows and some spread, else the group's
  value. Drift needs no minimum: with no rows the pull gives the group's share. A group with no rows in the measuring
  blocks gives no reading.
- Fix 1's blocks: (slot - the window's first slot) x 3 // the window's length in slots.
- A group's first dev slot is the first slot with one of its rows. A probability of exactly 0.5 keeps sign(RET_1).
- The exam: excess = the daily P&L minus sign(RET_1)'s; its Sharpe = mean / sd (ddof 1) x sqrt(252) and t = mean / sd x
  sqrt(dates); 0 and 0 for an excess with no spread (a try that never flips). Points = (accuracy - sign(RET_1)'s) x 100
  over the graded rows, as in books.py. By group: the group's graded rows, and per date its rows only. The correlation
  with always 1 is of the try's daily P&L. Flipped: the share of graded rows where the call is not sign(RET_1)'s.
- The floor: a try's lowest excess Sharpe over its three settings; its t is that setting's t.
- The placebo: 1,000 sign patterns, one sign per 30-slot block (slot // 30) of the graded dates, seed 41, the same for
  every try and setting. Placebo i's value is the highest floor, over all logged tries, of their sign-flipped daily
  excess. A try passes when its floor is above at least 950 of the 1,000 values (a tie does not count) and its t is at
  least 2.
- The decay check: the written setting only. A model's age on a date = the date's slot minus its decision; bands of 126
  slots. A model counts in a band only if dev covers the whole band. Per model: the mean over the band's dates of (its
  accuracy - sign(RET_1)'s) x 100; then the average over the models in the band.
- The try log (results/models_tries.csv) keeps every try ever run, with its first and last run and the SHA-256 of this
  file at its last run. Rerunning a try (a bug fix) replaces its columns in results/models_daily.csv. A try no longer in
  TRIES keeps its line and its columns, so it still counts in the placebo. A try whose settings change must get a new
  name (it is a new try): the run stops otherwise.
- Parallel: the 136 fits (68 decisions x 2 windows) run in WORKERS processes, each tree fit on THREADS threads. The
  model inputs go to cache/models/ (not committed) for the workers, with the calls' probabilities after the run.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import time as clock
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, fields

import numpy as np
import pandas as pd
from scipy.special import ndtr

import features as ft
import scoring as sc

OUT = os.path.join(sc.HERE, "results")
CACHE = os.path.join(sc.HERE, "cache", "models")
ANNUAL = sc.ANNUAL
GROUPS = (1, 2, 3, 4)
MODELS = ("ridge", "hier", "lgbm", "xgb")
MODEL_NAMES = {"ridge": "pooled ridge", "hier": "hierarchical", "lgbm": "LightGBM", "xgb": "XGBoost"}
WINDOWS = ("600", "all")
TRIES = tuple(f"{m}_{w}" for m in MODELS for w in WINDOWS)
WRITTEN = 1                                  # the written setting is the middle one of three
THIRDS = ((600, 1071), (1072, 1543), (1544, 2015))
BLOCK = 30
N_PLACEBOS, PLACEBO_SEED, BEAT, T_MIN = 1000, 41, 950, 2.0
BAND = 126
CORR_MAX = 0.5
WORKERS = 4
THREADS = 4

S_NAMES = ("size", "days2_5", "group_move", "s")
T_NAMES = ("ft22", "drift")
F_VOTES = ("f02_k10", "f03a", "f03b_k10", "f04z_k10", "f07", "f08_k10", "f09_k10", "f10_k10", "f11_k10", "f12",
           "f13z_k10", "f15", "f16_k10", "f18_k10", "f19", "f24", "f27_o1", "f27_o2", "f27_o3", "f28", "f29",
           "f30_k10", "f32_k10", "f33", "f34_k10", "f35", "f36")
F_CONDS = ("f05", "f06_k10", "f14_k10", "f17", "f20", "f25_k10", "f26_k10", "f31_k10", "f37", "f38", "f39")
F_GROUP = tuple(f"group{g}" for g in GROUPS)
F_NAMES = F_VOTES + F_CONDS + F_GROUP
INPUTS = S_NAMES + T_NAMES + F_NAMES
HIER_TERMS = ("constant", "s", "size", "days2_5")

LGB_PARAMS = (("objective", "binary"), ("num_leaves", 16), ("max_depth", 4), ("min_data_in_leaf", 3000),
              ("lambda_l2", 20.0), ("feature_fraction", 0.7), ("bagging_fraction", 0.7), ("bagging_freq", 1),
              ("learning_rate", 0.05), ("deterministic", True), ("force_row_wise", True), ("verbose", -1))
XGB_PARAMS = (("objective", "binary:logistic"), ("max_depth", 4), ("min_child_weight", 750.0), ("reg_lambda", 20.0),
              ("subsample", 0.7), ("colsample_bytree", 0.7), ("eta", 0.05), ("tree_method", "hist"),
              ("verbosity", 0))


@dataclass(frozen=True)
class Config:
    """The walk-forward's numbers (CLAUDE.md); test_models.py shrinks them for made-up data."""
    window: int = 600
    step: int = 21
    first: int = 600
    last_slot: int = 2015
    history: int = 600
    prior: int = ft.FT_PRIOR_ROWS
    blocks: int = 3
    ft_min_rows: int = ft.FT_MIN_ROWS
    hier_min_rows: int = 20
    penalties: tuple = (100.0, 1000.0, 10000.0)
    spreads: tuple = (0.5, 1.0, 2.0)
    rounds: tuple = (100, 200, 400)
    seeds: tuple = (0, 1, 2)
    threads: int = THREADS
    lgb: tuple = LGB_PARAMS
    xgb: tuple = XGB_PARAMS

    def decisions(self):
        return tuple(range(self.first, self.last_slot + 1, self.step))

    def settings(self, model):
        return {"ridge": self.penalties, "hier": self.spreads, "lgbm": self.rounds, "xgb": self.rounds}[model]

    def window_start(self, d, window):
        return max(0, d - self.window) if window == "600" else 0


def setting_label(model, value):
    if model == "ridge":
        return f"penalty {value:,.0f}"
    if model == "hier":
        return f"spread x{value:g}"
    return f"{value} rounds"


# ---------------------------------------------------------------- the question

def direction(ret1):
    """s: -1 where RET_1 is below 0, else +1 (flat or missing counts as up)."""
    return np.where(np.asarray(ret1, dtype=float) < 0, -1.0, 1.0)


def turn(x, s):
    """A voting value as "agrees with today's move": 0.5 + s (x - 0.5). No reading stays no reading."""
    return 0.5 + np.asarray(s, dtype=float) * (np.asarray(x, dtype=float) - 0.5)


def continued(target, s):
    """The label: 1 where sign(RET_1)'s call was right (up is right when target > 0, down when target <= 0)."""
    up = np.asarray(target, dtype=float) > 0
    return np.where(np.asarray(s) > 0, up, ~up).astype(np.int8)


def model_calls(p, s):
    """+1 or -1 per row: sign(RET_1) where P(yes) >= 0.5 or there is no P, the opposite where P < 0.5."""
    return np.where(np.asarray(p, dtype=float) < 0.5, -1.0, 1.0) * np.asarray(s, dtype=float)


# ---------------------------------------------------------------- inputs

def build_inputs(X, F_all=None):
    """S (rows x 4) and F (rows x 42) for the rows of X, from each row's own 20 days and its TS only (rule 1). X as for
    features.compute_all; F_all is its output, if already computed."""
    if F_all is None:
        F_all, _ = ft.compute_all(X)
    s = direction(X["RET_1"])
    R = X[ft.RET].to_numpy(dtype=float)
    _, sd20, _ = ft._mean_sd(R)
    m25, _, _ = ft._mean_sd(R[:, 1:5])
    with np.errstate(invalid="ignore", divide="ignore"):
        d25 = ndtr(m25 / sd20 * 2.0)
    S = np.column_stack([turn(F_all["f23"], s), turn(d25, s), turn(F_all["f01"], s), s])
    grp = X["GROUP"].to_numpy()
    H = F_all[[f"f27_h{h}" for h in GROUPS]].to_numpy(dtype=float)
    others = np.full((len(X), 3), np.nan)
    for g in GROUPS:
        m = grp == g
        others[m] = H[m][:, [h - 1 for h in GROUPS if h != g]]
    cols = []
    for name in F_VOTES:
        x = others[:, int(name[-1]) - 1] if name.startswith("f27_o") else F_all[name].to_numpy(dtype=float)
        cols.append(turn(x, s))
    cols += [F_all[name].to_numpy(dtype=float) for name in F_CONDS]
    cols += [(grp == g).astype(float) for g in GROUPS]
    return S, np.column_stack(cols)


def check_spec(cat):
    """F holds every other feature once: each voting family at 10 days where it has lookbacks (4 and 13: z only; 27 as
    three columns), every conditioner, and nothing of 1 and 23 (they are in S). Raises if the catalog disagrees."""
    role = dict(zip(cat["name"], cat["role"]))
    for name in F_VOTES:
        if not name.startswith("f27_o") and role.get(name) != "vote":
            raise ValueError(f"{name} is not a voting column")
    for name in F_CONDS:
        if role.get(name) != "cond":
            raise ValueError(f"{name} is not a conditioner column")
    picked = {n.split("_k")[0]: n for n in F_VOTES + F_CONDS if not n.startswith("f27_o")}
    for fam, rows in cat.groupby("family"):
        feature = int(rows["feature"].iloc[0])
        if feature in (1, 23, 27) or fam in ("f04pct", "f04mm", "f13pct", "f13mm"):
            continue
        if fam not in picked:
            raise ValueError(f"F has no column for {fam}")
        if rows["k"].notna().any() and not picked[fam].endswith("_k10"):
            raise ValueError(f"{fam} is not at 10 days")
    if len(F_NAMES) != 42 or len(INPUTS) != 48:
        raise ValueError("F needs 42 columns and the trees 48")


@dataclass
class Data:
    """Dev rows sorted by date (so by slot), with what the fits need. start[t] is the first row at slot t or later."""
    row_id: np.ndarray
    slot: np.ndarray
    date: np.ndarray
    group: np.ndarray
    alloc: np.ndarray
    r1: np.ndarray
    target: np.ndarray
    label: np.ndarray
    s: np.ndarray
    S: np.ndarray
    F: np.ndarray
    n_date: np.ndarray         # rows per date, every group
    date_slot: np.ndarray      # each date's slot
    alloc_group: np.ndarray    # each allocation's group
    first_slot: np.ndarray     # per group (index 1-4): its first slot; a huge number for a group with no rows
    start: np.ndarray


def make_data(X, target, date, date_slot, last_slot, F_all=None):
    """X: dev rows (TS, GROUP, ALLOCATION, ROW_ID, RET_*, SIGNED_VOLUME_*, MEDIAN_DAILY_TURNOVER); date: each row's
    position in the dates, which are sorted by slot; date_slot: each date's slot. Returns (Data, allocation names)."""
    S, F = build_inputs(X, F_all)
    target = np.asarray(target, dtype=float)
    if not np.isfinite(target).all():
        raise ValueError("every dev target must be present")
    if X.groupby("ALLOCATION")["GROUP"].nunique().max() > 1:
        raise ValueError("an allocation changes group")
    date = np.asarray(date, dtype=np.int64)
    date_slot = np.asarray(date_slot, dtype=np.int64)
    if np.any(np.diff(date_slot) < 0):
        raise ValueError("dates must be sorted by slot")
    o = np.argsort(date, kind="stable")
    alloc, names = pd.factorize(X["ALLOCATION"])
    group = X["GROUP"].to_numpy().astype(np.int64)
    s = direction(X["RET_1"])
    slot = date_slot[date]
    alloc_group = np.zeros(len(names), dtype=np.int64)
    alloc_group[alloc] = group
    first = np.full(5, 10 ** 9, dtype=np.int64)
    for g in GROUPS:
        if np.any(group == g):
            first[g] = slot[group == g].min()
    slot_o = slot[o]
    data = Data(row_id=X["ROW_ID"].to_numpy().astype(np.int64)[o], slot=slot_o, date=date[o], group=group[o],
                alloc=alloc.astype(np.int64)[o], r1=X["RET_1"].to_numpy(dtype=float)[o], target=target[o],
                label=continued(target, s)[o], s=s[o], S=S[o], F=F[o].astype(np.float32),
                n_date=np.bincount(date, minlength=len(date_slot)), date_slot=date_slot, alloc_group=alloc_group,
                first_slot=first, start=np.searchsorted(slot_o, np.arange(last_slot + 2), side="left"))
    return data, np.asarray(names)


def _cache_name(i, name):
    """A cache file per field, numbered: Windows does not tell s.npy from S.npy."""
    return f"{i:02d}_{name}.npy"


def save_data(data, folder):
    os.makedirs(folder, exist_ok=True)
    for i, f in enumerate(fields(Data)):
        np.save(os.path.join(folder, _cache_name(i, f.name)), getattr(data, f.name), allow_pickle=False)


def load_data(folder):
    return Data(**{f.name: np.load(os.path.join(folder, _cache_name(i, f.name)), mmap_mode="r", allow_pickle=False)
                   for i, f in enumerate(fields(Data))})


# ---------------------------------------------------------------- T: traits from the training window

def corr_by_key(key, a, b, n_keys, min_rows):
    """Pearson correlation of a and b within each key (two-pass, as features._corr_by), and the rows per key. No reading
    below min_rows or with no spread in either."""
    n = np.bincount(key, minlength=n_keys).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        ma = np.bincount(key, a, n_keys) / n
        mb = np.bincount(key, b, n_keys) / n
        da, db = a - ma[key], b - mb[key]
        ab = np.bincount(key, da * db, n_keys)
        aa = np.bincount(key, da * da, n_keys)
        bb = np.bincount(key, db * db, n_keys)
        c = ab / np.sqrt(aa * bb)
    return np.where((n >= min_rows) & (aa > 0) & (bb > 0), c, np.nan), n


def measure_traits(data, rows, cfg):
    """Per allocation, measured on the given rows (indices): ft22, 22's pulled correlation as in
    features.follow_through, and drift, the pulled share of target > 0 (not yet turned). NaN where the allocation's
    group has no rows."""
    n_a = len(data.alloc_group)
    a, g = data.alloc[rows], data.group[rows]
    r1, tg = data.r1[rows], data.target[rows]
    ok = np.isfinite(r1) & np.isfinite(tg)
    own, n = corr_by_key(a[ok], r1[ok], tg[ok], n_a, cfg.ft_min_rows)
    gcorr, _ = corr_by_key(g[ok], r1[ok], tg[ok], 5, cfg.ft_min_rows)
    gv = gcorr[data.alloc_group]
    with np.errstate(invalid="ignore"):
        pulled = (n * own + cfg.prior * gv) / (n + cfg.prior)
    ft22 = np.where(np.isfinite(own), pulled, gv)
    up = (tg > 0).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        gshare = np.bincount(g, up, 5) / np.bincount(g, minlength=5)
    drift = (np.bincount(a, up, n_a) + cfg.prior * gshare[data.alloc_group]) / (np.bincount(a, minlength=n_a) + cfg.prior)
    return ft22, drift


def window_traits(data, ws, we, lo, d, cfg):
    """T for the window's rows ws .. we - 1 (fix 1: a block's rows get T measured on the other blocks), and per
    allocation ft22 and drift measured on the whole window, for the rows called after the decision."""
    idx = np.arange(ws, we)
    ft22_w, drift_w = measure_traits(data, idx, cfg)
    blk = (np.asarray(data.slot[ws:we]) - lo) * cfg.blocks // (d - lo)
    a, s = np.asarray(data.alloc[ws:we]), np.asarray(data.s[ws:we])
    T = np.full((we - ws, 2), np.nan)
    for b in range(cfg.blocks):
        inb = blk == b
        if inb.any():
            f22, dr = measure_traits(data, idx[~inb], cfg)
            T[inb, 0] = f22[a[inb]]
            T[inb, 1] = turn(dr[a[inb]], s[inb])
    return T, ft22_w, drift_w


# ---------------------------------------------------------------- the four models

def linear_inputs(S, T):
    """S and T for the ridge, with missing readings at no lean (0.5; 0 for ft22)."""
    return np.column_stack([np.where(np.isnan(S), 0.5, S), np.nan_to_num(T[:, 0], nan=0.0),
                            np.where(np.isnan(T[:, 1]), 0.5, T[:, 1])])


class Ridge:
    """The label on standardized columns, one set of numbers for every allocation; one fit per penalty. The constant
    is not penalized."""

    def __init__(self, Z, y, penalties):
        self.mu = Z.mean(axis=0)
        sd = Z.std(axis=0)
        self.keep = sd > 1e-12
        self.sd = np.where(self.keep, sd, 1.0)
        Zc = self.scale(Z)
        self.const = float(np.mean(y))
        A, b = Zc.T @ Zc, Zc.T @ (y - self.const)
        self.coef = [np.linalg.solve(A + lam * np.eye(len(b)), b) for lam in penalties]

    def scale(self, Z):
        return (Z - self.mu) / self.sd * self.keep

    def predict(self, Z, k):
        return self.const + self.scale(Z) @ self.coef[k]


def hier_terms(S):
    """The hierarchical model's terms: per allocation 1, s, size - 0.5 and days 2-5 - 0.5; per group, the group's move
    - 0.5. Missing readings at no lean (0.5)."""
    Z = np.where(np.isnan(S), 0.5, S)
    return np.column_stack([np.ones(len(Z)), Z[:, 3], Z[:, 0] - 0.5, Z[:, 1] - 0.5]), Z[:, 2] - 0.5


class Hier:
    """Each allocation's four numbers pulled toward its group's: it keeps spread^2 / (spread^2 + noise^2) of its own
    difference from the group. Solved directly, no sampler."""

    def __init__(self, X4, z, y, alloc, group, alloc_group, min_rows):
        n_a = len(alloc_group)
        self.alloc_group = np.asarray(alloc_group)
        self.beta_g = np.full((5, 4), np.nan)
        self.gamma_g = np.full(5, np.nan)
        for g in GROUPS:
            m = group == g
            if m.sum() >= min_rows:
                coef, *_ = np.linalg.lstsq(np.column_stack([X4[m], z[m]]), y[m], rcond=None)
                self.beta_g[g], self.gamma_g[g] = coef[:4], coef[4]
        yr = y - self.gamma_g[group] * z
        use = np.isfinite(yr)
        a, X, yr = alloc[use], X4[use], yr[use]
        n = np.bincount(a, minlength=n_a)
        XX = np.zeros((n_a, 4, 4))
        Xy = np.zeros((n_a, 4))
        for i in range(4):
            Xy[:, i] = np.bincount(a, X[:, i] * yr, n_a)
            for j in range(i, 4):
                XX[:, i, j] = XX[:, j, i] = np.bincount(a, X[:, i] * X[:, j], n_a)
        yy = np.bincount(a, yr * yr, n_a)
        self.own = np.full((n_a, 4), np.nan)
        self.noise2 = np.full((n_a, 4), np.nan)
        for k in np.flatnonzero(n >= min_rows):
            if not np.linalg.cond(XX[k]) < 1e10:
                continue
            inv = np.linalg.inv(XX[k])
            b = inv @ Xy[k]
            s2 = max(yy[k] - b @ Xy[k], 0.0) / (n[k] - 4)
            self.own[k], self.noise2[k] = b, s2 * np.diag(inv)
        self.has = np.isfinite(self.own).all(axis=1) & np.isfinite(self.beta_g[self.alloc_group]).all(axis=1)
        self.spread2 = np.zeros((5, 4))
        for g in GROUPS:
            m = self.has & (self.alloc_group == g)
            if m.sum() >= 2:
                self.spread2[g] = np.maximum(0.0, self.own[m].var(axis=0, ddof=1) - self.noise2[m].mean(axis=0))

    def numbers(self, mult):
        """Each allocation's pulled numbers with the spread x mult; an allocation without its own fit: its group's."""
        base = self.beta_g[self.alloc_group]
        tau2 = self.spread2[self.alloc_group] * mult ** 2
        with np.errstate(invalid="ignore", divide="ignore"):
            keep = np.where(tau2 + self.noise2 > 0, tau2 / (tau2 + self.noise2), 0.0)
            out = base + keep * (self.own - base)
        return np.where(self.has[:, None], out, base)

    def predict(self, X4, z, alloc, group, mult):
        return (X4 * self.numbers(mult)[alloc]).sum(axis=1) + self.gamma_g[group] * z


def fit_lgbm(X, y, cfg, names=INPUTS):
    import lightgbm as lgb
    params = dict(cfg.lgb, num_threads=cfg.threads)
    return [lgb.train(dict(params, seed=seed), lgb.Dataset(X, label=y, feature_name=list(names)),
                      num_boost_round=max(cfg.rounds)) for seed in cfg.seeds]


def predict_lgbm(boosters, X, rounds, cfg=None):
    return np.mean([b.predict(X, num_iteration=rounds) for b in boosters], axis=0)


def gain_lgbm(boosters, rounds, names=INPUTS):
    g = np.mean([b.feature_importance("gain", iteration=rounds) for b in boosters], axis=0)
    return g / g.sum() if g.sum() > 0 else g


def fit_xgb(X, y, cfg, names=INPUTS):
    import xgboost as xgb
    params = dict(cfg.xgb, nthread=cfg.threads)
    dm = xgb.DMatrix(X, label=y, missing=np.nan, feature_names=list(names), nthread=cfg.threads)
    return [xgb.train(dict(params, seed=seed), dm, num_boost_round=max(cfg.rounds)) for seed in cfg.seeds]


def predict_xgb(boosters, X, rounds, cfg):
    import xgboost as xgb
    dm = xgb.DMatrix(X, missing=np.nan, feature_names=boosters[0].feature_names, nthread=cfg.threads)
    return np.mean([b.predict(dm, iteration_range=(0, rounds)) for b in boosters], axis=0)


def gain_xgb(boosters, rounds, names=INPUTS):
    out = np.zeros(len(names))
    for b in boosters:
        score = b[0:rounds].get_score(importance_type="total_gain")
        out += np.array([score.get(n, 0.0) for n in names])
    return out / out.sum() if out.sum() > 0 else out


TREES = {"lgbm": (fit_lgbm, predict_lgbm, gain_lgbm), "xgb": (fit_xgb, predict_xgb, gain_xgb)}


# ---------------------------------------------------------------- one decision

def run_decision(data, d, window, cfg, models=MODELS):
    """Fit the models of one decision and window, and call. Returns the live rows' probabilities at the three settings
    (rows: indices into data), the written setting's daily excess on every later dev date (the decay check), and what
    the fits learned. Only window rows' targets are read for the fits."""
    t0 = clock.time()
    lo = cfg.window_start(d, window)
    st = data.start
    end = cfg.last_slot + 1
    ws, we, cs, ce, de = int(st[lo]), int(st[d]), int(st[d]), int(st[min(d + cfg.step, end)]), int(st[end])
    ok_group = np.array([g > 0 and d - int(data.first_slot[g]) >= cfg.history for g in range(5)])
    rows = np.arange(cs, de)[ok_group[np.asarray(data.group[cs:de])]]     # this decision's calls, now and later
    live = rows < ce
    out = dict(d=d, window=window, rows=rows[live].astype(np.int64), probs={}, decay={}, fits=[], n_train=we - ws,
               n_called=int(live.sum()), n_later=len(rows))
    if len(rows) == 0 or we <= ws:
        out["secs"] = clock.time() - t0
        return out
    T_tr, ft22_w, drift_w = window_traits(data, ws, we, lo, d, cfg)
    a_l, g_l = data.alloc[rows], data.group[rows]
    T_l = np.column_stack([ft22_w[a_l], turn(drift_w[a_l], data.s[rows])])
    S_tr, S_l = np.asarray(data.S[ws:we]), data.S[rows]
    y = np.asarray(data.label[ws:we], dtype=float)
    date0 = int(data.date[cs])
    n_dates = int(data.date[de - 1]) - date0 + 1
    later_date = data.date[rows] - date0
    later_sign = 2.0 * (1.0 - 2.0 * data.label[rows])           # a flip's excess on a row: +2 if right, -2 if wrong
    later_n = np.asarray(data.n_date[date0:date0 + n_dates], dtype=float)
    fits = out["fits"]

    def finish(model, p_written, p_live):
        out["probs"][model] = np.vstack([p_written[live] if k == WRITTEN else p_live[k] for k in range(3)]).astype(
            np.float32)
        e = np.bincount(later_date, weights=(p_written < 0.5) * later_sign, minlength=n_dates)
        out["decay"][model] = (date0, e / later_n)

    if "ridge" in models:
        t = clock.time()
        rg = Ridge(linear_inputs(S_tr, T_tr), y, cfg.penalties)
        Z_l = linear_inputs(S_l, T_l)
        P = [rg.predict(Z_l, k) for k in range(3)]
        finish("ridge", P[WRITTEN], [p[live] for p in P])
        fits += [("ridge", f"coef_{n}", float(c) if kept else np.nan)
                 for n, c, kept in zip(S_NAMES + T_NAMES, rg.coef[WRITTEN], rg.keep)]
        fits += [("ridge", "constant", rg.const), ("ridge", "seconds", clock.time() - t)]
    if "hier" in models:
        t = clock.time()
        X4_tr, z_tr = hier_terms(S_tr)
        X4_l, z_l = hier_terms(S_l)
        hm = Hier(X4_tr, z_tr, y, np.asarray(data.alloc[ws:we]), np.asarray(data.group[ws:we]), data.alloc_group,
                  cfg.hier_min_rows)
        P = [hm.predict(X4_l, z_l, a_l, g_l, m) for m in cfg.spreads]
        finish("hier", P[WRITTEN], [p[live] for p in P])
        for g in GROUPS:
            if np.isfinite(hm.gamma_g[g]):
                fits += [("hier", f"g{g}_{term}", float(hm.beta_g[g, j])) for j, term in enumerate(HIER_TERMS)]
                fits += [("hier", f"g{g}_spread_{term}", float(np.sqrt(hm.spread2[g, j])))
                         for j, term in enumerate(HIER_TERMS)]
                fits += [("hier", f"g{g}_group_move", float(hm.gamma_g[g])),
                         ("hier", f"g{g}_own_fits", int(np.sum(hm.has & (data.alloc_group == g))))]
        fits.append(("hier", "seconds", clock.time() - t))
    tree_models = [m for m in ("lgbm", "xgb") if m in models]
    if tree_models:
        X_tr = np.column_stack([S_tr, T_tr, np.asarray(data.F[ws:we])]).astype(np.float32)
        X_l = np.column_stack([S_l, T_l, data.F[rows]]).astype(np.float32)
        for model in tree_models:
            t = clock.time()
            fit, predict, gain = TREES[model]
            boosters = fit(X_tr, y, cfg)
            r = cfg.rounds
            p_written = predict(boosters, X_l, r[WRITTEN], cfg)
            p_live = [None if k == WRITTEN else predict(boosters, X_l[live], r[k], cfg) for k in range(3)]
            finish(model, p_written, p_live)
            fits += [(model, f"gain_{n}", float(v)) for n, v in zip(INPUTS, gain(boosters, r[WRITTEN]))]
            fits.append((model, "seconds", clock.time() - t))
    out["secs"] = clock.time() - t0
    return out


_DATA = None


def _init(folder):
    global _DATA
    _DATA = load_data(folder)


def _task(d, window, cfg):
    return run_decision(_DATA, d, window, cfg)


# ---------------------------------------------------------------- the exam

def sharpe_t(e):
    """Annualised Sharpe and t of a daily series (ddof 1); 0 and 0 for a series with no spread."""
    e = np.asarray(e, dtype=float)
    if len(e) < 2:
        return 0.0, 0.0
    sd = e.std(ddof=1)
    if not sd > 1e-15:
        return 0.0, 0.0
    sr = e.mean() / sd
    return float(sr * np.sqrt(ANNUAL)), float(sr * np.sqrt(len(e)))


def sharpe_rows(E):
    """The annualised Sharpe of each row of E (series x dates), as sharpe_t."""
    E = np.asarray(E, dtype=float)
    m, sd = E.mean(axis=1), E.std(axis=1, ddof=1)
    ok = sd > 1e-15
    return np.where(ok, m / np.where(ok, sd, 1.0), 0.0) * np.sqrt(ANNUAL)


class Exam:
    """The graded rows (slots cfg.first .. cfg.last_slot), their dates, and the yardsticks' daily P&L."""

    def __init__(self, data, cfg):
        self.rows = np.flatnonzero((np.asarray(data.slot) >= cfg.first) & (np.asarray(data.slot) <= cfg.last_slot))
        d = np.asarray(data.date)[self.rows]
        self.dates = np.unique(d)
        self.pos = np.searchsorted(self.dates, d)
        self.cnt = np.bincount(self.pos, minlength=len(self.dates))
        self.slot = np.asarray(data.date_slot)[self.dates]
        self.group = np.asarray(data.group)[self.rows]
        self.bet = np.where(np.asarray(data.target)[self.rows] > 0, 1.0, -1.0)
        self.base = np.asarray(data.s)[self.rows]
        self.base_daily = self.daily(self.base)
        self.a1_daily = self.daily(np.ones(len(self.rows)))

    def daily(self, calls, mask=None):
        """Each date's P&L, 2 x (accuracy - 0.5), over all its rows, or (with a mask) over the masked rows only, on
        the dates that have some."""
        w = np.asarray(calls, dtype=float) * self.bet
        if mask is None:
            return np.bincount(self.pos, w, len(self.dates)) / self.cnt
        n = np.bincount(self.pos[mask], minlength=len(self.dates))
        p = np.bincount(self.pos[mask], w[mask], len(self.dates))
        keep = n > 0
        return p[keep] / n[keep]

    def metrics(self, p_rows):
        """The exam's numbers for probabilities on the graded rows (NaN: no model call). Returns (numbers, excess)."""
        c = model_calls(p_rows, self.base)
        right, base_right = c * self.bet > 0, self.base * self.bet > 0
        p = self.daily(c)
        e = p - self.base_daily
        sh, t = sharpe_t(e)
        flipped = c != self.base
        out = dict(acc=float(right.mean()), points=100 * float(right.mean() - base_right.mean()), sharpe_excess=sh,
                   t_excess=t, sharpe=sharpe_t(p)[0], corr_always1=float(np.corrcoef(p, self.a1_daily)[0, 1]),
                   called=float(np.isfinite(np.asarray(p_rows, dtype=float)).mean()), flipped=float(flipped.mean()),
                   flips_right=float(right[flipped].mean()) if flipped.any() else np.nan)
        for i, (a, z) in enumerate(THIRDS, 1):
            md = (self.slot >= a) & (self.slot <= z)
            mr = md[self.pos]
            out[f"sharpe_excess_third{i}"] = sharpe_t(e[md])[0]
            out[f"points_third{i}"] = 100 * float(right[mr].mean() - base_right[mr].mean()) if mr.any() else np.nan
        for g in GROUPS:
            m = self.group == g
            if m.any():
                out[f"points_g{g}"] = 100 * float(right[m].mean() - base_right[m].mean())
                out[f"sharpe_excess_g{g}"] = sharpe_t(self.daily(c, m) - self.daily(self.base, m))[0]
            else:
                out[f"points_g{g}"] = out[f"sharpe_excess_g{g}"] = np.nan
        return out, e


def placebo_signs(slot, n=N_PLACEBOS, seed=PLACEBO_SEED):
    """n sign patterns (+1 or -1) over the graded dates, one sign per 30-slot block."""
    _, inv = np.unique(np.asarray(slot) // BLOCK, return_inverse=True)
    rng = np.random.default_rng(seed)
    return np.where(rng.random((n, inv.max() + 1)) < 0.5, -1.0, 1.0)[:, inv]


def placebo_best(E_by_try, slot, n=N_PLACEBOS, seed=PLACEBO_SEED):
    """Each placebo's value: the highest floor over the tries of their sign-flipped daily excess. E_by_try maps each
    logged try to its (3 settings x dates) daily excess."""
    signs = placebo_signs(slot, n, seed)
    floors = [np.min(np.stack([sharpe_rows(signs * e) for e in E]), axis=0) for E in E_by_try.values()]
    return np.max(np.stack(floors), axis=0)


def judge(lines, E_by_try, slot):
    """The dev exam: each try's floor and its t, against the placebo bar over all logged tries."""
    best = placebo_best(E_by_try, slot)
    bar = float(np.sort(best)[BEAT - 1])
    out = []
    for tr in TRIES:
        s = lines[lines["try"] == tr].sort_values("setting_index")
        k = int(np.argmin(s["sharpe_excess"].to_numpy()))
        floor, t = float(s["sharpe_excess"].iloc[k]), float(s["t_excess"].iloc[k])
        beaten = int(np.sum(floor > best))
        out.append(dict(**{"try": tr}, model=tr.split("_")[0], window=tr.split("_")[1], floor=floor, t_floor=t,
                        floor_setting=s["setting"].iloc[k], placebo_bar=bar, placebos_beaten=beaten,
                        beats_placebo=beaten >= BEAT, t_ok=t >= T_MIN, passes=bool(beaten >= BEAT and t >= T_MIN)))
    return pd.DataFrame(out), best


def decay_table(results, data, cfg):
    """The decay check: per try, decision and full band, the written setting's mean daily excess on the band's dates."""
    lines = []
    for r in results:
        d = r["d"]
        for model, (date0, e) in r["decay"].items():
            band = (np.asarray(data.date_slot[date0:date0 + len(e)]) - d) // BAND
            for b in np.unique(band):
                if d + BAND * (b + 1) - 1 > cfg.last_slot:
                    continue
                mb = band == b
                lines.append({"try": f"{model}_{r['window']}", "decision": d, "band": int(b), "dates": int(mb.sum()),
                              "excess": float(e[mb].mean()), "points": float(50 * e[mb].mean())})
    return pd.DataFrame(lines, columns=["try", "decision", "band", "dates", "excess", "points"])


# ---------------------------------------------------------------- the try log and the files

LOG_COLUMNS = ["try", "model", "window", "settings", "written", "first_run", "last_run", "runs", "code_sha256"]


def code_sha256():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def update_log(path, cfg, sha, now):
    """Every try ever run stays in the log. A rerun keeps its first run and counts one more; a changed try stops."""
    lines = pd.read_csv(path, dtype=str).to_dict("records") if os.path.exists(path) else []
    by_try = {line["try"]: line for line in lines}
    for tr in TRIES:
        model, window = tr.split("_")
        settings = " / ".join(setting_label(model, v) for v in cfg.settings(model))
        if tr in by_try:
            line = by_try[tr]
            if line["settings"] != settings:
                raise ValueError(f"{tr}'s settings changed: a changed try is a new try and needs a new name")
            line.update(last_run=now, runs=str(int(line["runs"]) + 1), code_sha256=sha)
        else:
            line = {"try": tr, "model": model, "window": window, "settings": settings,
                    "written": setting_label(model, cfg.settings(model)[WRITTEN]), "first_run": now, "last_run": now,
                    "runs": "1", "code_sha256": sha}
            lines.append(line)
            by_try[tr] = line
    log = pd.DataFrame(lines, columns=LOG_COLUMNS)
    log.to_csv(path, index=False)
    return log


def daily_frame(path, ts, ex, E_now):
    """The graded dates' yardsticks and every logged try's daily excess at its three settings (columns try_0, try_1,
    try_2; _1 is the written setting). Columns of tries not run now are kept from the old file."""
    df = pd.DataFrame({"TS": ts, "time": ex.slot, "rows": ex.cnt, "sign_ret1": ex.base_daily, "always_1": ex.a1_daily})
    if os.path.exists(path):
        old = pd.read_csv(path)
        if len(old) == len(df) and (old["TS"].to_numpy() == df["TS"].to_numpy()).all():
            keep = [c for c in old.columns if c not in df.columns and c.rsplit("_", 1)[0] not in E_now]
            df = pd.concat([df, old[keep]], axis=1)
    for tr, E in E_now.items():
        for k in range(3):
            df[f"{tr}_{k}"] = E[k]
    return df


def logged_excess(df, log):
    """Every logged try's (3 x dates) daily excess, from the daily file."""
    out = {}
    for tr in log["try"]:
        cols = [f"{tr}_{k}" for k in range(3)]
        if all(c in df.columns for c in cols):
            out[tr] = df[cols].to_numpy().T
    return out


def yardsticks(ex, ts, books_path):
    """sign(RET_1) and always 1 on the graded rows, and from results/books_daily.csv (if there) Ball at 1.2 (weighted,
    stops off, fallback on) and the fallback switch alone. Also whether books.py's sign(RET_1) P&L matches this file's."""
    lines = []
    for name, calls in (("sign(RET_1)", ex.base), ("always 1", np.ones(len(ex.rows)))):
        p = ex.daily(calls)
        lines.append((name, p))
    check = None
    if os.path.exists(books_path):
        b = pd.read_csv(books_path, usecols=["TS", "sign_ret1", "fallback_switch_alone", "Ball_12_weighted_s0_f1"])
        b = b.set_index("TS").reindex(ts)
        check = float(np.nanmax(np.abs(b["sign_ret1"].to_numpy() - ex.base_daily)))
        lines += [("Ball at 1.2 (weighted, stops off, fallback on)", b["Ball_12_weighted_s0_f1"].to_numpy()),
                  ("fallback switch alone", b["fallback_switch_alone"].to_numpy())]
    out = []
    for name, p in lines:
        e = p - ex.base_daily
        sh, t = sharpe_t(e)
        out.append(dict(name=name, sharpe=sharpe_t(p)[0], points=50 * float(np.mean(e)), sharpe_excess=sh, t_excess=t,
                        thirds=[sharpe_t(e[(ex.slot >= a) & (ex.slot <= z)])[0] for a, z in THIRDS]))
    return out, check


# ---------------------------------------------------------------- the report

def fmt(x, nd=2, sign=True):
    if x is None or not np.isfinite(x):
        return "-"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def report(exam, verdict, yard, books_check, decay, fits, ex, cfg, groups_from, log, secs, sha):
    n_logged = len(log)
    L = ["# The models on the development walk-forward", "",
         f"Dev only, graded on slots {cfg.first}-{cfg.last_slot} ({len(ex.dates):,} dates, {len(ex.rows):,} rows). "
         "Rules: CLAUDE.md, \"Restart\", \"The models\"; the choices it leaves open are in `models.py`'s docstring. "
         f"Made by `python models.py` (models.py SHA-256 {sha[:16]}...).", "",
         f"- Each try is one model on one window, refitted at the {len(cfg.decisions())} decisions "
         f"({cfg.first}, {cfg.first + cfg.step}, ..., {cfg.decisions()[-1]}). Each fit calls the {cfg.step} slots "
         "after its decision: a row keeps `sign(RET_1)` where the model's P(continues) is 0.5 or more, and is flipped "
         "where it is below.",
         "- Groups get model calls from decision " + ", ".join(f"{groups_from[g]} (group {g})" for g in GROUPS)
         + "; until then their rows keep `sign(RET_1)`.",
         "- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252); t: mean / sd x "
         "sqrt(dates). Points: the accuracy minus `sign(RET_1)`'s, x 100.",
         "- Floor: a try's lowest excess Sharpe over its three settings (the written one is the middle one).",
         f"- Pass (the ticket into the freeze): the floor beats 95% of {N_PLACEBOS:,} placebos and its t is at least "
         f"{T_MIN:g}. A placebo flips the sign of every logged try's daily excess per 30-slot block (the same flips for "
         f"all) and keeps the best floor across the tries ({n_logged} logged).", ""]
    L += ["## The dev exam", "",
          "| try | floor (excess Sharpe) | at setting | t at the floor | placebo bar | placebos beaten | passes |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in verdict.to_dict("records"):
        L.append(f"| {r['try']} | {fmt(r['floor'])} | {r['floor_setting']} | {fmt(r['t_floor'])} | "
                 f"{fmt(r['placebo_bar'])} | {r['placebos_beaten']:,} of {N_PLACEBOS:,} | "
                 f"{'yes' if r['passes'] else 'no'} |")
    n_pass = int(verdict["passes"].sum())
    L += ["", f"{n_pass} of {len(verdict)} tries pass." + ("" if n_pass else
          " With none passing, step 4's rule gives `sign(RET_1)` as the submission unless the rules change."), ""]
    L += ["## Each try at each setting", "",
          "| try | setting | accuracy | points | excess Sharpe | t | excess Sharpe by third | points by group "
          "(1/2/3/4) | excess Sharpe by group (1/2/3/4) | corr. with always 1 | flipped | flips right |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in exam.to_dict("records"):
        w = " (written)" if r["setting_index"] == WRITTEN else ""
        L.append(f"| {r['try']} | {r['setting']}{w} | {r['acc']:.2%} | {fmt(r['points'])} | "
                 f"{fmt(r['sharpe_excess'])} | {fmt(r['t_excess'])} | "
                 + " / ".join(fmt(r[f"sharpe_excess_third{i}"]) for i in (1, 2, 3)) + " | "
                 + " / ".join(fmt(r[f"points_g{g}"]) for g in GROUPS) + " | "
                 + " / ".join(fmt(r[f"sharpe_excess_g{g}"]) for g in GROUPS)
                 + f" | {fmt(r['corr_always1'], sign=False)} | {r['flipped']:.1%} | "
                 + (f"{r['flips_right']:.1%}" if np.isfinite(r["flips_right"]) else "-") + " |")
    L += ["", "## Yardsticks on the same slots", "",
          "| call | Sharpe | points | excess Sharpe | t | excess Sharpe by third |", "| --- | --- | --- | --- | --- | --- |"]
    for y in yard:
        L.append(f"| {y['name']} | {fmt(y['sharpe'], sign=False)} | {fmt(y['points'])} | {fmt(y['sharpe_excess'])} | "
                 f"{fmt(y['t_excess'])} | " + " / ".join(fmt(v) for v in y["thirds"]) + " |")
    if books_check is not None:
        L += ["", f"The books' rows come from `results/books_daily.csv` (points here: the mean over dates). Its "
              f"`sign(RET_1)` daily P&L matches this file's to {books_check:.1e}."]
    L += ["", "## The decay check (written settings; report only)", "",
          "Points over `sign(RET_1)` by the model's age (slots since its decision), averaged over the models that "
          "reach the whole band. A fit's own calls are the first 21 slots of the first band.", ""]
    if not decay.empty:
        bands = sorted(decay["band"].unique())
        L += ["| try | " + " | ".join(f"{BAND * b}-{BAND * b + BAND - 1}" for b in bands) + " |",
              "| --- | " + " | ".join("---" for _ in bands) + " |"]
        for tr in TRIES:
            s = decay[decay["try"] == tr].groupby("band")["points"].mean()
            L.append(f"| {tr} | " + " | ".join(fmt(s.get(b, np.nan)) for b in bands) + " |")
        n = decay[decay["try"] == TRIES[0]].groupby("band")["decision"].nunique()
        L.append("| models | " + " | ".join(str(int(n.get(b, 0))) for b in bands) + " |")
    L += ["", "## What the fits learned (median over the decisions)", ""]
    if not fits.empty:
        for window in WINDOWS:
            f = fits[(fits["window"] == window)]
            rc = f[(f["model"] == "ridge") & f["item"].str.startswith("coef_")].groupby("item")["value"].median()
            if len(rc):
                L.append(f"- ridge_{window}, standardized numbers at penalty 1,000: "
                         + ", ".join(f"{n} {rc.get('coef_' + n, np.nan):+.4f}" for n in S_NAMES + T_NAMES) + ".")
            h = f[f["model"] == "hier"].groupby("item")["value"].median()
            for g in GROUPS:
                if f"g{g}_constant" in h:
                    L.append(f"- hier_{window}, group {g}: numbers " + ", ".join(
                        f"{t} {h[f'g{g}_{t}']:+.4f}" for t in HIER_TERMS) + f", group move {h[f'g{g}_group_move']:+.4f}"
                        "; spreads " + ", ".join(f"{t} {h[f'g{g}_spread_{t}']:.4f}" for t in HIER_TERMS)
                        + f"; allocations with their own fit {h[f'g{g}_own_fits']:.0f}.")
            for model in ("lgbm", "xgb"):
                gsh = f[(f["model"] == model) & f["item"].str.startswith("gain_")].groupby("item")["value"].mean()
                if len(gsh):
                    top = gsh.sort_values(ascending=False).head(10)
                    L.append(f"- {model}_{window}, inputs by share of gain (mean over decisions): "
                             + ", ".join(f"{i[5:]} {v:.0%}" for i, v in top.items()) + ".")
    secs_by = fits[fits["item"] == "seconds"].groupby("model")["value"].sum() / 60 if not fits.empty else pd.Series()
    L += ["", f"Run time: {secs / 60:.1f} min (fitting, summed over workers: "
          + ", ".join(f"{m} {secs_by.get(m, 0):.1f} min" for m in MODELS) + "). Files: results/models_tries.csv (the "
          "try log), results/models_exam.csv (every try and setting, and the verdict), results/models_daily.csv (the "
          "graded dates' daily excess of every logged try; _1 is the written setting), results/models_decay.csv, "
          "results/models_fits.csv (what each fit learned)."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- the main run

def main(workers=WORKERS, threads=THREADS, out=OUT, cache=CACHE):
    t0 = clock.time()
    cfg = Config(threads=threads)
    sha = code_sha256()
    dev = sc.load_dev()
    F_all, cat = ft.compute_all(dev.X)
    check_spec(cat)
    data, _ = make_data(dev.X, dev.target, dev.date, dev.dates["time"].to_numpy(), cfg.last_slot, F_all)
    del F_all
    save_data(data, cache)
    groups_from = {g: next((d for d in cfg.decisions() if d - int(data.first_slot[g]) >= cfg.history), None)
                   for g in GROUPS}
    print(f"inputs ready: {len(data.slot):,} dev rows ({(clock.time() - t0) / 60:.1f} min); model calls from decision "
          + ", ".join(f"{v} (group {g})" for g, v in groups_from.items()), flush=True)
    tasks = sorted(((d, w) for d in cfg.decisions() for w in WINDOWS),
                   key=lambda t: (-(t[0] - cfg.window_start(*t)), t[0], t[1]))
    results = []
    with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(cache,)) as pool:
        futures = [pool.submit(_task, d, w, cfg) for d, w in tasks]
        for i, f in enumerate(as_completed(futures), 1):
            r = f.result()
            results.append(r)
            print(f"[{(clock.time() - t0) / 60:5.1f} min] {i}/{len(tasks)}: decision {r['d']}, window {r['window']} "
                  f"({r['n_train']:,} training rows, {r['secs']:.0f} s)", flush=True)
    results.sort(key=lambda r: (r["d"], r["window"]))

    n = len(data.slot)
    P = {tr: np.full((3, n), np.nan, np.float32) for tr in TRIES}
    for r in results:
        for model, probs in r["probs"].items():
            P[f"{model}_{r['window']}"][:, r["rows"]] = probs
    np.savez_compressed(os.path.join(cache, "probs.npz"), row_id=np.asarray(data.row_id), **P)

    ex = Exam(data, cfg)
    ts = dev.dates["TS"].to_numpy()[ex.dates]
    lines, E_now = [], {}
    for tr in TRIES:
        model = tr.split("_")[0]
        E = []
        for k, v in enumerate(cfg.settings(model)):
            m, e = ex.metrics(P[tr][k][ex.rows])
            lines.append({"try": tr, "model": model, "window": tr.split("_")[1], "setting_index": k,
                          "setting": setting_label(model, v), **m})
            E.append(e)
        E_now[tr] = np.stack(E)
    exam = pd.DataFrame(lines)
    now = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
    log = update_log(os.path.join(out, "models_tries.csv"), cfg, sha, now)
    daily_path = os.path.join(out, "models_daily.csv")
    daily = daily_frame(daily_path, ts, ex, E_now)
    daily.to_csv(daily_path, index=False)
    verdict, _ = judge(exam, logged_excess(daily, log), ex.slot)
    exam = exam.merge(verdict[["try", "floor", "t_floor", "placebo_bar", "placebos_beaten", "passes"]], on="try")
    exam.to_csv(os.path.join(out, "models_exam.csv"), index=False)
    decay = decay_table(results, data, cfg)
    decay.to_csv(os.path.join(out, "models_decay.csv"), index=False)
    fits = pd.DataFrame([dict(decision=r["d"], window=r["window"], model=m, item=i, value=v)
                         for r in results for m, i, v in r["fits"]]
                        + [dict(decision=r["d"], window=r["window"], model="all", item=i, value=r[i])
                           for r in results for i in ("n_train", "n_called", "n_later", "secs")])
    fits.to_csv(os.path.join(out, "models_fits.csv"), index=False)
    yard, books_check = yardsticks(ex, ts, os.path.join(out, "books_daily.csv"))
    secs = clock.time() - t0
    with open(os.path.join(out, "models_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(exam, verdict, yard, books_check, decay, fits, ex, cfg, groups_from, log, secs, sha))
    print("the dev exam (floor = lowest excess Sharpe of three settings; t at the floor):")
    for r in verdict.to_dict("records"):
        print(f"  {r['try']:10s} floor {r['floor']:+.2f} (t {r['t_floor']:+.2f}), beats {r['placebos_beaten']} of "
              f"{N_PLACEBOS} placebos -> {'PASS' if r['passes'] else 'no'}")
    print(f"placebo bar {verdict['placebo_bar'].iloc[0]:+.2f}; {int(verdict['passes'].sum())} of {len(verdict)} pass")
    print(f"wrote {os.path.join(out, 'models_report.md')} ({secs / 60:.1f} min)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=WORKERS, help="worker processes (default 4)")
    ap.add_argument("--threads", type=int, default=THREADS, help="threads per tree fit (default 4)")
    a = ap.parse_args()
    main(workers=a.workers, threads=a.threads)
