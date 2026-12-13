"""The sealed walk-forward, step 4's pick and the submission (CLAUDE.md, "Restart": the calendar, "The models" and
step 4; plan items 12 and 13). Written and checked before the freeze, without reading the sealed block.

    python sealed.py --hashes        the SHA-256 of every file the run reads, for the freeze table (plan item 11)
    python sealed.py --dry-run       a rehearsal on a stand-in: dev slots 1546-2015 copied to slots 2016-2485 in place
                                     of the embargo and the sealed block, which are never read. Writes to
                                     cache/sealed_dry/ (not committed). Its numbers mean nothing: they are dev again
    python sealed.py --open-sealed   the sealed run, once (rule 2). It stops unless every frozen file matches the freeze
                                     table in CLAUDE.md and results/sealed_report.md does not exist. Writes
                                     results/sealed_*.csv, results/sealed_report.md and submission_sealed.csv

The run, as CLAUDE.md writes it:
1. Rows: every train row (dev, embargo, sealed) in X_train's order, each date at its slot (qrt_date_order.csv).
   Inputs come from each row's own 20 days and its TS (rule 1): features.compute_all and the models' S.
2. The pick, locked in before the freeze (Kiran, 13 Dec; CLAUDE.md step 4): CANDIDATES holds ridge_600 alone, at
   its written setting (penalty 1,000). It passed the 12 Dec dev exam (checked against results/models_exam.csv). At
   each sealed decision d = 2028, 2049, ..., 2469 (22), it is fitted on its window (slots d - 600 .. d - 1) with T
   from the window (fix 1), as models.run_decision fits it, and calls the slots d .. d + 20 (to 2485). The code
   takes any list of candidates (the checks use four); the run has this one.
   Report only (Kiran, 13 Dec, before the sealed run), REPORTED: the other tries that passed a dev exam, ridge_all,
   hier_600, hier_all (the 12 Dec exam) and ens_600 (the bar over all 14 logged tries), at their written settings,
   refitted the same way. ens_600's P is the mean of ridge_600's and hier_600's (BLENDS). They are never picked and
   do not call the test rows. One "survives" if it passes the pick's test: excess Sharpe above 0 and correlation with
   always 1 under 0.5.
3. The yardsticks (never picked): sign(RET_1); always 1; Ball at 1.2 (B, uncapped, floor 1.2, weighted, stops off,
   fallback on); the fallback switch alone. For Ball: step 2's grid for the real series (grid.py) at each decision
   from 1923 to 2469 (1923 is the first whose 126-slot book is still live at slot 2036), step 3's books (books.py)
   and their walk. The fallback switch chooses at the same decisions.
4. Graded on slots 2036-2485: each line's accuracy, points, the Sharpe and t of its excess over sign(RET_1), its
   own Sharpe and the correlation of its daily P&L with always 1's, by half and by group; the placebo as
   information.
5. Step 4 (locked in): ridge_600 calls the test rows if its sealed excess Sharpe is above 0 and its correlation
   with always 1 is under 0.5. Otherwise the submission is sign(RET_1). (With more candidates, pick_of would take
   the highest excess Sharpe among those that qualify.)
6. The test: the pick fitted once more on its window ending at slot 2485 (a decision at slot 2486), with T from that
   window, then its calls on X_test's rows: S from each row's own 20 days and its TS, T looked up by ALLOCATION. The
   file: ROW_ID,prediction (1 up, 0 down) in X_test's order.
Nothing about the sealed block is printed before the run has written its files.

Checks (reported; the dry run stops on a failed one; none of them changes a call):
- the grid at the dev decisions 1923-2007, recomputed here, equals results/grid_series.csv;
- the books' members at those decisions equal results/books_members.csv (their stops are not compared: the holds now
  run past slot 2015);
- each model line, fitted here at decision 2007, calls slots 2007-2015 as the dev runs did (cache/models/probs.npz;
  ens_600: cache/models_extra/probs_extra.npz).

Choices CLAUDE.md leaves open (DEFAULT):
- The gate: CLAUDE.md's freeze table is the lines "<sha256>  <file>" under the heading "## Freeze". It must list every
  file of FROZEN (the code, its inputs from earlier steps, and the three data files), each with its current SHA-256,
  and every module of this folder that the run loads must be in CODE. "Once": results/sealed_report.md, written
  last, must not exist.
- The run stops before computing anything if X_train and y_train do not line up, a TS is not in the date order file,
  a target is missing, or an allocation changes group.
- The candidates' fits are models.run_decision's at the written setting: the same windows, T (fix 1 for the training
  rows, the whole window for the calls), late-group rule (600 slots of history; every group has it by 2028) and
  no-lean fills. A probability of exactly 0.5 keeps sign(RET_1).
- An allocation missing from the window gets its group's T and numbers through models.py's pull (no rows: the
  group's value). One that never appears in train (none does in X_test) takes an extra, empty allocation of its
  group, which gives the same.
- The books read the grid's lines after a round trip through the CSV form grid.py writes and books.py reads (6
  significant digits), so they weigh the same numbers books.py did. Feature 22 at each decision is grid.py's (fix 1
  in the window; the whole window for the hold).
- Ties in pick_of (more than one candidate): the earlier in CANDIDATES.
- Halves of the graded slots: 2036-2260 and 2261-2485. By group: the group's graded rows, and per date its rows only.
- The placebo (information only): 1,000 sign patterns, one per 30-slot block of the graded dates (slot // 30), seed
  42. A line's "placebos beaten": how many of its own sign-flipped excess Sharpes its excess Sharpe is above. The
  candidates' bar: per placebo, the highest excess Sharpe over the candidates under the same flips; the bar is the
  950th lowest, and a candidate's count is of the placebos whose best it is above. With one candidate, that is its
  own count, and the report leaves the bar out.
- Dev numbers beside the sealed ones (the report's dev-against-sealed table; slots 600-2015, 1,441 dates): the model
  lines' written settings from results/models_exam.csv (ens_600: results/models_extra_exam.csv); the yardsticks from
  their daily P&L in results/books_daily.csv, each date's accuracy weighted by its rows (its allocations in
  qrt_date_order.csv), which gives sign(RET_1)'s accuracy in the exams (it stops if not). Which dev exam each model
  line passed comes from results/models_extra_verdict.csv (both exams; the run stops if the pick did not pass the
  12 Dec exam or a report-only line passed neither).
- The stand-in (dry run only): dev slots 1546-2015 (475 dates, 124,018 rows) moved by 470 slots, with TS labels
  prefixed "STANDIN_" and ROW_IDs raised by 10,000,000.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import os
import re
import sys
import time as clock
from dataclasses import replace

import numpy as np
import pandas as pd

import agreement as ag
import books as bk
import features as ft
import grid
import models as md
import scoring as sc

HERE = sc.HERE
OUT = os.path.join(HERE, "results")
DRY_OUT = os.path.join(HERE, "cache", "sealed_dry")
REPORT = "sealed_report.md"
SUBMISSION = "submission_sealed.csv"
DRY_SUBMISSION = "submission_dry_run_not_for_submitting.csv"
PROBS_DEV = os.path.join(md.CACHE, "probs.npz")
PROBS_EXTRA = os.path.join(md.CACHE_EXTRA, "probs_extra.npz")

CANDIDATES = ("ridge_600",)                       # the pick, locked in (Kiran, 13 Dec; CLAUDE.md step 4)
REPORTED = ("ridge_all", "hier_600", "hier_all", "ens_600")   # information only (Kiran, 13 Dec): never picked
BLENDS = {"ens_600": ("ridge_600", "hier_600")}   # a blend's P: the mean of its two parts' (written settings)
YARDSTICKS = ("sign(RET_1)", "always 1", "Ball at 1.2", "fallback switch alone")
MODEL_LINES = CANDIDATES + REPORTED
LINES = MODEL_LINES + YARDSTICKS
BALL = ("Ball", 1.2, "weighted", False)           # version, floor, voting, stops; the fallback switch is on
DEV_FIRST = 600                                    # the first decision of the walk-forward
FIRST = 2028                                       # the first sealed decision; then every 21 slots to 2469
LAST_SLOT = 2485
GRADED = (2036, 2485)
HALVES = ((2036, 2260), (2261, 2485))
CHECK_DECISION = 2007                              # the last dev decision, refitted here and compared
STAND_IN = (1546, 2015)                            # the dry run: dev slots copied to 2016-2485
STAND_IN_TO = 2016
ROW_ID_SHIFT = 10_000_000
N_PLACEBOS, PLACEBO_SEED, BEAT = 1000, 42, 950
CORR_MAX = 0.5
TOLERANCE = 1e-5                                   # the probability check (the dev run kept float32)

CODE = ("sealed.py", "models.py", "grid.py", "books.py", "agreement.py", "features.py", "scoring.py", "screen.py",
        "screen_pairs.py")
INPUTS = ("qrt_date_order.csv", "results/screen_singles.csv", "results/screen_pairs_written.csv",
          "results/screen_pairs_sweep.csv", "results/grid_series.csv", "results/books_members.csv",
          "results/books_daily.csv", "results/models_exam.csv", "results/models_extra_exam.csv",
          "results/models_extra_verdict.csv")
DATA = ("X_train_9xQjqvZ.csv", "y_train_Ppwhaz8.csv", "X_test_1zTtEnD.csv")
FROZEN = CODE + INPUTS + DATA
FREEZE_HEADING = "## Freeze"
HASH_LINE = re.compile(r"^([0-9a-f]{64})  (\S(?:.*\S)?)$")
DERIVED = ("date", "time", "fold")                 # columns scoring.make_dev adds to X


# ---------------------------------------------------------------- the freeze and the gate

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_table(folder=HERE, files=FROZEN):
    return {name: sha256_file(os.path.join(folder, name)) for name in files}


def read_freeze(path):
    """The freeze table: the lines "<sha256>  <file>" in CLAUDE.md's section headed "## Freeze" (to the next "## ")."""
    table, inside = {}, False
    with open(path, encoding="utf-8") as f:
        for line in f.read().splitlines():
            if line.startswith("## "):
                inside = line.strip() == FREEZE_HEADING
            elif inside:
                m = HASH_LINE.match(line.strip())
                if m:
                    table[m.group(2)] = m.group(1)
    return table


def local_modules(folder=HERE):
    """The files of the modules loaded from this folder."""
    here = os.path.normcase(os.path.abspath(folder))
    out = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and os.path.normcase(os.path.dirname(os.path.abspath(f))) == here:
            out.add(os.path.basename(f))
    return out


def check_freeze(folder=HERE, files=FROZEN, code=CODE):
    """The sealed run's gate (rule 2). It stops unless the run has not been made, CLAUDE.md has a freeze table, every
    frozen file's SHA-256 matches it, and every module of this folder that is loaded is frozen code. Returns the
    hashes."""
    if os.path.exists(os.path.join(folder, "results", REPORT)):
        raise SystemExit(f"results/{REPORT} exists: the sealed run has been made, and rule 2 says once")
    table = read_freeze(os.path.join(folder, "CLAUDE.md"))
    if not table:
        raise SystemExit("CLAUDE.md has no freeze table: the code is not frozen, so the sealed block stays closed")
    now = hash_table(folder, files)
    bad = [name for name, h in now.items() if table.get(name) != h]
    if bad:
        raise SystemExit("not as frozen (missing from the table or changed): " + ", ".join(bad))
    loose = sorted(local_modules(folder) - set(code))
    if loose:
        raise SystemExit("modules loaded but not frozen: " + ", ".join(loose))
    return now


def passed_dev_exam(path=os.path.join(OUT, "models_exam.csv")):
    """The tries that passed the dev exam, in models.TRIES order."""
    v = pd.read_csv(path).groupby("try")["passes"].first()
    return tuple(t for t in md.TRIES if t in v.index and bool(v[t]))


def dev_passes(path=os.path.join(OUT, "models_extra_verdict.csv")):
    """Per logged try: (passed the 12 Dec dev exam, passed the bar over all 14 logged tries), from the 13 Dec
    verdict file, which has both."""
    v = pd.read_csv(path).set_index("try")
    return {t: (v.loc[t, "passed_12dec"] in (True, "True"), bool(v.loc[t, "passes"])) for t in v.index}


# ---------------------------------------------------------------- the rows

def load_all(folder=HERE):
    """Every train row, dev, embargo and sealed, as a scoring.Dev: the sealed run only, after the gate. It stops before
    any other work if the files do not line up, a target is missing or an allocation changes group."""
    X = pd.read_csv(os.path.join(folder, DATA[0]))
    y = pd.read_csv(os.path.join(folder, DATA[1]))
    order = pd.read_csv(os.path.join(folder, "qrt_date_order.csv"))
    if not np.array_equal(X["ROW_ID"].to_numpy(), y["ROW_ID"].to_numpy()):
        raise SystemExit("X_train and y_train rows are not in the same order: stopped before anything was computed")
    if not X["TS"].isin(order["TS"]).all():
        raise SystemExit("a TS is missing from the date order file: stopped before anything was computed")
    target = y["target"].to_numpy(dtype=float)
    if not np.isfinite(target).all():
        raise SystemExit("a target is missing: stopped before anything was computed")
    if X.groupby("ALLOCATION")["GROUP"].nunique().max() > 1:
        raise SystemExit("an allocation changes group: stopped before anything was computed")
    return sc.make_dev(X, target, order)


def stand_in(dev, lo=STAND_IN[0], hi=STAND_IN[1], to=STAND_IN_TO):
    """The dry run's rows: dev's, then a copy of dev slots lo .. hi moved to slots to .. to + hi - lo, in place of the
    embargo and the sealed block, with new TS labels and ROW_IDs. Reads dev rows only."""
    raw = [c for c in dev.X.columns if c not in DERIVED]
    m = ((dev.X["time"] >= lo) & (dev.X["time"] <= hi)).to_numpy()
    C = dev.X.loc[m, raw].copy()
    C["TS"] = "STANDIN_" + C["TS"].astype(str)
    C["ROW_ID"] = C["ROW_ID"] + ROW_ID_SHIFT
    X = pd.concat([dev.X[raw], C], ignore_index=True)
    d = dev.dates[["TS", "time"]]
    cd = d[(d["time"] >= lo) & (d["time"] <= hi)]
    order = pd.concat([d, pd.DataFrame({"TS": "STANDIN_" + cd["TS"].astype(str), "time": cd["time"] + (to - lo)})],
                      ignore_index=True)
    order["fold"] = -1
    return sc.make_dev(X, np.concatenate([np.asarray(dev.target), np.asarray(dev.target)[m]]), order)


# ---------------------------------------------------------------- the candidates

def with_unknown(data):
    """data with one more allocation per group, with no rows: a test row whose allocation never appears in train takes
    its group's, so it gets the group's T and numbers, as an allocation missing from the window does."""
    return replace(data, alloc_group=np.concatenate([np.asarray(data.alloc_group), np.asarray(md.GROUPS)]))


def groups_ok(data, d, cfg):
    """Per group index 0-4: whether the group gets model calls at decision d (600 slots of history before it)."""
    return np.array([g > 0 and d - int(data.first_slot[g]) >= cfg.history for g in range(5)])


class Fit:
    """A candidate fitted at decision d on its window, at its written setting, as models.run_decision fits it: T for
    the window's rows by fix 1, and per allocation T measured on the whole window for the rows it calls."""

    def __init__(self, data, d, window, model, cfg):
        if model not in ("ridge", "hier"):
            raise ValueError(f"{model} is not a candidate's model")
        self.model, self.cfg, self.d, self.window = model, cfg, d, window
        self.lo = cfg.window_start(d, window)
        ws, we = int(data.start[self.lo]), int(data.start[d])
        if we <= ws:
            raise ValueError(f"no training rows at decision {d}")
        self.n_train = we - ws
        T_tr, self.ft22, self.drift = md.window_traits(data, ws, we, self.lo, d, cfg)
        S_tr = np.asarray(data.S[ws:we])
        y = np.asarray(data.label[ws:we], dtype=float)
        if model == "ridge":
            self.fit = md.Ridge(md.linear_inputs(S_tr, T_tr), y, cfg.penalties)
        else:
            X4, z = md.hier_terms(S_tr)
            self.fit = md.Hier(X4, z, y, np.asarray(data.alloc[ws:we]), np.asarray(data.group[ws:we]),
                               data.alloc_group, cfg.hier_min_rows)

    def predict(self, S, alloc, group, s):
        """P(yes) for rows given by their S, allocation (index), group and s."""
        S = np.asarray(S, dtype=float)
        alloc = np.asarray(alloc, dtype=np.int64)
        if self.model == "ridge":
            T = np.column_stack([self.ft22[alloc], md.turn(self.drift[alloc], s)])
            return self.fit.predict(md.linear_inputs(S, T), md.WRITTEN)
        X4, z = md.hier_terms(S)
        return self.fit.predict(X4, z, alloc, np.asarray(group, dtype=np.int64), self.cfg.spreads[md.WRITTEN])

    def numbers(self):
        """What the fit learned: the ridge's standardized numbers and constant; the hierarchical model's group numbers."""
        if self.model == "ridge":
            out = {f"coef_{n}": float(c) if keep else np.nan
                   for n, c, keep in zip(md.S_NAMES + md.T_NAMES, self.fit.coef[md.WRITTEN], self.fit.keep)}
            out["constant"] = float(self.fit.const)
            return out
        out = {}
        for g in md.GROUPS:
            out.update({f"g{g}_{term}": float(self.fit.beta_g[g, j]) for j, term in enumerate(md.HIER_TERMS)})
            out[f"g{g}_group_move"] = float(self.fit.gamma_g[g])
        return out


def live_rows(data, d, cfg):
    """The rows a fit at decision d calls: slots d .. d + step - 1 (to cfg.last_slot), in groups with enough history."""
    st, end = data.start, cfg.last_slot + 1
    cs, ce = int(st[min(d, end)]), int(st[min(d + cfg.step, end)])
    return np.arange(cs, ce)[groups_ok(data, d, cfg)[np.asarray(data.group[cs:ce])]]


def walk_tries(tries):
    """The tries a walk fits: each try that is not a blend, and each blend's two parts, once each, in order."""
    out = []
    for tr in tries:
        for t in BLENDS.get(tr, (tr,)):
            if t not in out:
                out.append(t)
    return tuple(out)


def model_walk(data, cfg, tries=MODEL_LINES):
    """Each try's P(yes) on data's rows from its fits at cfg's decisions (NaN where it makes no call; a blend: the mean
    of its parts'), and what each fit learned."""
    fitted = walk_tries(tries)
    P = {tr: np.full(len(data.slot), np.nan) for tr in fitted}
    info = []
    for d in cfg.decisions():
        rows = live_rows(data, d, cfg)
        for tr in fitted:
            model, window = tr.split("_")
            f = Fit(data, d, window, model, cfg)
            if len(rows):
                P[tr][rows] = f.predict(data.S[rows], data.alloc[rows], data.group[rows], data.s[rows])
            info.append({"decision": d, "try": tr, "window_lo": f.lo, "train_rows": f.n_train,
                         "called_rows": len(rows), **f.numbers()})
    for tr in tries:
        if tr in BLENDS:
            a, b = BLENDS[tr]
            P[tr] = (P[a] + P[b]) / 2.0
    return {tr: P[tr] for tr in tries}, pd.DataFrame(info)


def test_calls(data, names, X_test, pick, cfg):
    """The test rows' calls (+1 up, -1 down), P(yes) and s. The pick is fitted once more at slot cfg.last_slot + 1, on
    its window ending at the last slot, with T from that window; without a pick the calls are sign(RET_1). data must
    come from with_unknown."""
    if len(data.alloc_group) != len(names) + len(md.GROUPS):
        raise ValueError("test_calls needs data from with_unknown")
    F_t, _ = ft.compute_all(X_test)
    S_t, _ = md.build_inputs(X_test, F_t)
    s_t = md.direction(X_test["RET_1"])
    if pick is None:
        return s_t.copy(), np.full(len(s_t), np.nan), s_t, None
    g_t = X_test["GROUP"].to_numpy().astype(np.int64)
    idx = pd.Index(names).get_indexer(X_test["ALLOCATION"].to_numpy())
    a_t = np.where(idx >= 0, idx, len(names) + g_t - 1)
    model, window = pick.split("_")
    d = cfg.last_slot + 1
    f = Fit(data, d, window, model, cfg)
    p = np.where(groups_ok(data, d, cfg)[g_t], f.predict(S_t, a_t, g_t, s_t), np.nan)
    return md.model_calls(p, s_t), p, s_t, f


def write_submission(path, row_id, calls):
    """ROW_ID,prediction: 1 where the call is up, 0 where it is down, in the given (X_test's) order."""
    sub = pd.DataFrame({"ROW_ID": np.asarray(row_id), "prediction": (np.asarray(calls) > 0).astype(np.int64)})
    sub.to_csv(path, index=False, lineterminator="\n")
    return sub


# ---------------------------------------------------------------- the books (Ball at 1.2) and the fallback switch

def roundtrip(df):
    """A table as grid.py writes it and books.py reads it back: 6 significant digits, an empty text missing."""
    buf = io.StringIO()
    df.to_csv(buf, index=False, float_format="%.6g")
    buf.seek(0)
    out = pd.read_csv(buf, keep_default_na=False, na_values=[""])
    if "unit" in out:
        out["unit"] = out["unit"].astype(str)
    return out


def grid_lines(fr, series, cols, level, f22):
    """Step 2's grid for the real series at fr's decisions, as grid.main runs its real source, in its CSV form.
    f22(d) gives feature 22 for decision d."""
    src = grid.Source(cols, level)
    windows = {u: fr.windows_for(u) for u in grid.UNITS}
    lines = []
    for s in series:
        if not s.uses_22:
            lines += grid.run_series(fr, s, src, windows)
    live = [s for s in series if s.uses_22]
    if live:
        for w, d in enumerate(fr.decisions):
            cols["f22"] = f22(int(d))
            wins = {u: (np.array([w]) if fr.active[u][w] else np.array([], dtype=np.int64)) for u in grid.UNITS}
            for s in live:
                lines += grid.run_series(fr, s, src, wins)
    t = pd.DataFrame(lines).sort_values(["copy", "decision", "unit", "series"], kind="stable")
    return roundtrip(t.reset_index(drop=True))


def ball_walk(r1, fr, lines, cols, defs, f22, slot, group, date):
    """Ball at 1.2 and the fallback switch alone, from step 3's books at fr's decisions, as books.main builds and walks
    them. Returns (Ball's calls, the fallback switch's calls, the real books' members, the fallback choices)."""
    lines_by = {}
    for (d, u), df in lines.groupby(["decision", "unit"], sort=False):
        lines_by.setdefault(int(d), {})[(-1, str(u))] = df
    uses22 = frozenset(sid for sid, s in defs.items() if s.uses_22)
    books, hold_rows, members = bk.build_books(fr, slot, group, date, fr.bet, lines_by, [-1], cols, defs, f22=f22,
                                               uses22=uses22, log=None)
    version, floor, voting, stops = BALL
    total = bk.totals_for(books[(-1, grid.TAGS[floor])], hold_rows, slot, len(slot))[(version, voting, stops)]
    base = ag.ret1_calls(r1)
    calls3 = (base, np.ones(len(base), dtype=np.int8), bk.reverse_calls(r1))
    choice = bk.fallback_choices(fr, date, group, fr.bet, calls3)
    fb = bk.fallback_calls(choice, fr.decisions, slot, group, calls3)
    members = pd.DataFrame(members, columns=["decision", "unit", "floor", "position", "of", "series", "kind",
                                             "feature_col", "partner_col", "t", "direction", "share", "floor_sharpe",
                                             "sharpe", "sd_daily", "halved_after", "out_after"])
    return bk.calls_from_total(total, fb), fb, members, choice


def book_decisions(cfg):
    """The decisions the books need: every decision of the walk-forward (from slot 600, every 21 slots, to the last
    sealed one) whose 126-slot book is live on a graded slot."""
    return tuple(d for d in range(DEV_FIRST, cfg.last_slot + 1, cfg.step) if d + bk.HOLD > GRADED[0])


# ---------------------------------------------------------------- grading

class Grade:
    """The graded rows (slots lo .. hi, in the rows' own order) and their dates: each line's daily P&L and numbers."""

    def __init__(self, date, slot, group, target, base, date_slot, lo=GRADED[0], hi=GRADED[1], halves=HALVES):
        self.rows = np.flatnonzero((np.asarray(slot) >= lo) & (np.asarray(slot) <= hi))
        self.dates, self.pos = np.unique(np.asarray(date)[self.rows], return_inverse=True)
        self.cnt = np.bincount(self.pos, minlength=len(self.dates))
        self.slot = np.asarray(date_slot)[self.dates]
        self.group = np.asarray(group)[self.rows]
        self.bet = np.where(np.asarray(target, dtype=float)[self.rows] > 0, 1.0, -1.0)
        self.base = np.asarray(base, dtype=float)[self.rows]
        self.halves = halves
        self.base_daily = self.daily(self.base)
        self.a1_daily = self.daily(np.ones(len(self.rows)))

    def daily(self, c, mask=None):
        """Each date's P&L, 2 x (accuracy - 0.5), over its graded rows, or (with a mask) over the masked rows only, on
        the dates that have some. c: calls on the graded rows."""
        w = np.asarray(c, dtype=float) * self.bet
        if mask is None:
            return np.bincount(self.pos, w, len(self.dates)) / self.cnt
        n = np.bincount(self.pos[mask], minlength=len(self.dates))
        p = np.bincount(self.pos[mask], w[mask], len(self.dates))
        keep = n > 0
        return p[keep] / n[keep]

    def line(self, calls):
        """A line's numbers from its calls on every row (+1 / -1). Returns (numbers, daily P&L, daily excess)."""
        c = np.asarray(calls, dtype=float)[self.rows]
        right, base_right = c * self.bet > 0, self.base * self.bet > 0
        p = self.daily(c)
        e = p - self.base_daily
        sh, t = md.sharpe_t(e)
        flipped = c != self.base
        with np.errstate(invalid="ignore", divide="ignore"):
            corr = float(np.corrcoef(p, self.a1_daily)[0, 1]) if np.std(p) > 0 else np.nan
        out = dict(acc=float(right.mean()), points=100 * float(right.mean() - base_right.mean()), sharpe_excess=sh,
                   t_excess=t, sharpe=md.sharpe_t(p)[0], corr_always1=corr, up=float((c > 0).mean()),
                   flipped=float(flipped.mean()), flips_right=float(right[flipped].mean()) if flipped.any() else np.nan)
        for i, (a, z) in enumerate(self.halves, 1):
            m_d = (self.slot >= a) & (self.slot <= z)
            m_r = m_d[self.pos]
            out[f"sharpe_excess_half{i}"] = md.sharpe_t(e[m_d])[0]
            out[f"points_half{i}"] = 100 * float(right[m_r].mean() - base_right[m_r].mean()) if m_r.any() else np.nan
        for g in md.GROUPS:
            m = self.group == g
            if m.any():
                out[f"points_g{g}"] = 100 * float(right[m].mean() - base_right[m].mean())
                out[f"sharpe_excess_g{g}"] = md.sharpe_t(self.daily(c, m) - self.daily(self.base, m))[0]
            else:
                out[f"points_g{g}"] = out[f"sharpe_excess_g{g}"] = np.nan
        return out, p, e


def placebo_info(E, slot, candidates=CANDIDATES, n=N_PLACEBOS, seed=PLACEBO_SEED):
    """Information only. Per line: how many of its own sign-flipped excess Sharpes (n patterns, one sign per 30-slot
    block) its excess Sharpe is above. For the candidates: the bar (the BEAT-th lowest of each placebo's best excess
    Sharpe over the candidates, under the same flips) and how many of those bests each is above."""
    signs = md.placebo_signs(slot, n, seed)
    own = {k: md.sharpe_rows(signs * e) for k, e in E.items()}
    real = {k: md.sharpe_t(e)[0] for k, e in E.items()}
    beaten = {k: int(np.sum(real[k] > own[k])) for k in E}
    present = [c for c in candidates if c in E]
    if not present:
        return beaten, np.nan, {}
    best = np.max(np.stack([own[c] for c in present]), axis=0)
    return beaten, float(np.sort(best)[BEAT - 1]), {c: int(np.sum(real[c] > best)) for c in present}


def role_of(line):
    return "candidate" if line in CANDIDATES else "report only" if line in REPORTED else "yardstick"


def numbers_pass(numbers):
    """Per line: the pick's test, excess Sharpe above 0 and correlation with always 1 under 0.5 (a model line that
    passes it "survives")."""
    return {k: bool(r["sharpe_excess"] > 0 and r["corr_always1"] < CORR_MAX) for k, r in numbers.items()}


def pick_of(numbers, candidates=CANDIDATES):
    """Step 4: the candidate with the highest excess Sharpe among those with an excess Sharpe above 0 and a
    correlation with always 1 under 0.5 (ties: the earlier); None if none qualifies. Locked in, the candidates are
    ridge_600 alone: it is the pick if it qualifies."""
    best = None
    for c in candidates:
        r = numbers.get(c)
        if r is None or not (r["sharpe_excess"] > 0 and r["corr_always1"] < CORR_MAX):
            continue
        if best is None or r["sharpe_excess"] > numbers[best]["sharpe_excess"]:
            best = c
    return best


# ---------------------------------------------------------------- checks against the dev runs

def same_table(new, old, key, columns=None):
    """Whether two tables (in CSV form) hold the same lines by key and the same values in the given columns (all
    shared columns by default; then the column sets must match too). Returns (equal, lines, what differs)."""
    if columns is None:
        diff = sorted(set(new.columns) ^ set(old.columns))
        columns = sorted(set(new.columns) & set(old.columns))
    else:
        diff = []
    a = new.sort_values(key, kind="stable").reset_index(drop=True)
    b = old.sort_values(key, kind="stable").reset_index(drop=True)
    if len(a) != len(b):
        return False, (len(a), len(b)), ["the line count"]
    bad = list(diff)
    for c in columns:
        x, y = a[c], b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.to_numpy(dtype=float), y.to_numpy(dtype=float)
            eq = (xv == yv) | (np.isnan(xv) & np.isnan(yv))
        else:
            xa, ya = x.isna().to_numpy(), y.isna().to_numpy()
            same = np.array([str(p) == str(q) for p, q in zip(x.to_numpy(dtype=object), y.to_numpy(dtype=object))],
                            dtype=bool)
            eq = (xa & ya) | (~xa & ~ya & same)
        if not np.all(eq):
            bad.append(c)
    return not bad, len(a), bad


def check_grid(lines, decisions, path=os.path.join(OUT, "grid_series.csv")):
    old = pd.read_csv(path, keep_default_na=False, na_values=[""])
    old["unit"] = old["unit"].astype(str)
    return same_table(lines[lines["decision"].isin(decisions)], old[old["decision"].isin(decisions)],
                      ["decision", "unit", "series"])


MEMBER_COLUMNS = ("of", "series", "kind", "feature_col", "partner_col", "t", "direction", "share", "floor_sharpe",
                  "sharpe", "sd_daily")


def check_members(members, decisions, path=os.path.join(OUT, "books_members.csv")):
    old = pd.read_csv(path, keep_default_na=False, na_values=[""])
    old["unit"] = old["unit"].astype(str)
    new = roundtrip(members[members["decision"].isin(decisions)])
    return same_table(new, old[old["decision"].isin(decisions)], ["decision", "unit", "floor", "position"],
                      MEMBER_COLUMNS)


def check_probs(data, cfg, d=CHECK_DECISION, paths=(PROBS_DEV, PROBS_EXTRA), tries=MODEL_LINES):
    """Each try fitted here at decision d (a blend: the mean of its parts') against the dev runs' P(yes) at its written
    setting (the first of paths that has it), on the rows both have. Returns {try: (rows compared, largest
    difference)}, (0, NaN) for a try no file has, or None without any file."""
    dev = {}
    for path in paths:
        if os.path.exists(path):
            with np.load(path) as z:
                for tr in tries:
                    if tr in z.files and tr not in dev:
                        dev[tr] = (z["row_id"], z[tr][md.WRITTEN])
    if not dev:
        return None
    rows = live_rows(data, d, cfg)
    fits = {}

    def p_of(tr):
        if tr in BLENDS:
            a, b = BLENDS[tr]
            return (p_of(a) + p_of(b)) / 2.0
        if tr not in fits:
            model, window = tr.split("_")
            fits[tr] = Fit(data, d, window, model, cfg).predict(data.S[rows], data.alloc[rows], data.group[rows],
                                                                data.s[rows])
        return fits[tr]

    out = {}
    for tr in tries:
        if tr not in dev:
            out[tr] = (0, np.nan)
            continue
        row_id, dev_p = dev[tr]
        at = pd.Index(row_id).get_indexer(np.asarray(data.row_id)[rows])
        p = p_of(tr)
        m = at >= 0
        m[m] = np.isfinite(dev_p[at[m]])
        out[tr] = (int(m.sum()), float(np.max(np.abs(p[m] - dev_p[at[m]]))) if m.any() else np.nan)
    return out


BOOK_COLUMNS = {"sign(RET_1)": "sign_ret1", "always 1": "always_1", "Ball at 1.2": "Ball_12_weighted_s0_f1",
                "fallback switch alone": "fallback_switch_alone"}


def dev_stats(folder=OUT, order_path=os.path.join(HERE, "qrt_date_order.csv")):
    """Each line's accuracy, points, excess Sharpe and t on the development walk-forward (slots 600-2015), for the
    report's dev-against-sealed table. The model lines: their written setting (results/models_exam.csv,
    results/models_extra_exam.csv). The yardsticks: from their daily P&L (results/books_daily.csv), each date's
    accuracy, (P&L + 1) / 2, weighted by its rows (its allocations, qrt_date_order.csv). sign(RET_1)'s accuracy found
    that way must match the exams' (each try's accuracy minus its points), or it stops."""
    ex = pd.concat([pd.read_csv(os.path.join(folder, f)) for f in ("models_exam.csv", "models_extra_exam.csv")])
    w = ex[ex["setting_index"] == md.WRITTEN].drop_duplicates("try").set_index("try")
    out = {c: {k: float(w.loc[c, k]) for k in ("acc", "points", "sharpe_excess", "t_excess")}
           for c in MODEL_LINES if c in w.index}
    b = pd.read_csv(os.path.join(folder, "books_daily.csv"), usecols=["TS", "time"] + list(BOOK_COLUMNS.values()))
    b = b.merge(pd.read_csv(order_path, usecols=["TS", "time", "allocations"]), on=["TS", "time"], how="left",
                validate="one_to_one")
    n = b["allocations"].to_numpy(dtype=float)
    base = b["sign_ret1"].to_numpy(dtype=float)
    acc = {k: float(np.sum(n * (b[c].to_numpy(dtype=float) + 1) / 2) / np.sum(n)) for k, c in BOOK_COLUMNS.items()}
    if not np.allclose(w["acc"] - w["points"] / 100, acc["sign(RET_1)"], rtol=0, atol=1e-6):
        raise ValueError("sign(RET_1)'s dev accuracy differs between the exams and the books")
    for k, c in BOOK_COLUMNS.items():
        sh, t = (0.0, 0.0) if k == "sign(RET_1)" else md.sharpe_t(b[c].to_numpy(dtype=float) - base)
        out[k] = dict(acc=acc[k], points=(acc[k] - acc["sign(RET_1)"]) * 100, sharpe_excess=float(sh),
                      t_excess=float(t))
    return out


def dev_dates(folder=OUT):
    """The development walk-forward's graded dates (slots 600-2015)."""
    return len(pd.read_csv(os.path.join(folder, "books_daily.csv"), usecols=["time"]))


# ---------------------------------------------------------------- the run

def run(rows, X_test, out, submission, cfg=None, dry=False, checks=True, hashes=None, log=print):
    """The sealed walk-forward on rows (a scoring.Dev of every train row, or the dry run's stand-in), the pick, the
    test calls, the files and the report. Returns (the lines' numbers, the pick)."""
    t0 = clock.time()
    cfg = cfg or md.Config(first=FIRST, last_slot=LAST_SLOT)
    if (cfg.first - DEV_FIRST) % cfg.step:
        raise ValueError("the sealed decisions must continue the walk-forward's")

    def note(msg):
        if log:
            log(f"[{(clock.time() - t0) / 60:5.1f} min] {msg}")

    X, target = rows.X, np.asarray(rows.target, dtype=float)
    slot = X["time"].to_numpy().astype(np.int64)
    group = np.asarray(rows.group, dtype=np.int64)
    date = np.asarray(rows.date, dtype=np.int64)
    date_slot = rows.dates["time"].to_numpy().astype(np.int64)
    if slot.max() > cfg.last_slot:
        raise ValueError("rows after the last slot")
    r1 = X["RET_1"].to_numpy(dtype=float)
    F_all, cat = ft.compute_all(X)
    md.check_spec(cat)
    series = grid.step1_series(pd.read_csv(os.path.join(OUT, "screen_singles.csv")),
                               pd.read_csv(os.path.join(OUT, "screen_pairs_written.csv")),
                               pd.read_csv(os.path.join(OUT, "screen_pairs_sweep.csv")), cat)
    defs = {s.sid: s for s in series}
    names = sorted({c for s in series for h in (s,) + s.shadows for c in h.columns() if c != "f22"})
    cols = {n: F_all[n].to_numpy(dtype=float) for n in names}
    level = dict(zip(cat["name"], cat["level"]))
    level["f22"] = "row"
    data, alloc_names = md.make_data(X, target, date, date_slot, cfg.last_slot, F_all)
    del F_all
    order = np.argsort(date, kind="stable")
    if not np.array_equal(np.asarray(data.row_id), X["ROW_ID"].to_numpy().astype(np.int64)[order]):
        raise ValueError("the models' rows are not the rows sorted by date")
    data = with_unknown(data)
    note(f"inputs ready: {len(X):,} rows, {len(names)} book columns")

    P, fits = model_walk(data, cfg)
    note(f"models: {len(cfg.decisions())} decisions x {len(walk_tries(MODEL_LINES))} fits")

    decisions = book_decisions(cfg)
    fr = grid.Frame(date, group, rows.y, date_slot, decisions=decisions, window=grid.WINDOW)
    f22_cache = {}

    def f22(d):
        if d not in f22_cache:
            f22_cache[d] = grid.f22_for_decision(X, target, slot, d)
        return f22_cache[d]

    lines = grid_lines(fr, series, cols, level, f22)
    note(f"grid: {len(lines):,} lines at {len(decisions)} decisions ({decisions[0]}-{decisions[-1]})")
    ball, fb, members, choice = ball_walk(r1, fr, lines, cols, defs, f22, slot, group, date)
    note("books built and walked")

    base = ag.ret1_calls(r1).astype(float)
    if not np.array_equal(base, md.direction(r1)):
        raise ValueError("sign(RET_1) differs between books.py and models.py")
    calls = {}
    for tr in MODEL_LINES:
        c = np.empty(len(X))
        c[order] = md.model_calls(P[tr], np.asarray(data.s))
        calls[tr] = c
    calls.update({"sign(RET_1)": base, "always 1": np.ones(len(X)), "Ball at 1.2": ball.astype(float),
                  "fallback switch alone": fb.astype(float)})
    gr = Grade(date, slot, group, target, base, date_slot)
    numbers, daily, excess = {}, {}, {}
    for name in LINES:
        numbers[name], daily[name], excess[name] = gr.line(calls[name])
    beaten, bar, cand_beaten = placebo_info(excess, gr.slot)
    pick = pick_of(numbers)

    calls_t, p_t, s_t, f_t = test_calls(data, alloc_names, X_test, pick, cfg)
    note("test calls made")

    found = {}
    if checks:
        dev_decisions = [d for d in decisions if d <= CHECK_DECISION]
        found["grid"] = check_grid(lines, dev_decisions)
        found["members"] = check_members(members, dev_decisions)
        found["probs"] = check_probs(data, cfg)
        found["dev_decisions"] = dev_decisions
    dev = dev_stats() if checks else {}
    dev_pass = dev_passes() if checks else {}
    n_dev = dev_dates() if checks else None

    os.makedirs(out, exist_ok=True)
    passes = numbers_pass(numbers)
    table = pd.DataFrame([{"line": k, "role": role_of(k), **numbers[k],
                           "placebos_beaten": beaten[k], "beats_best_of_candidates": cand_beaten.get(k, np.nan),
                           "candidates_bar": bar if k in CANDIDATES else np.nan,
                           "qualifies": bool(k in CANDIDATES and passes[k]),
                           "survives": passes[k] if k in MODEL_LINES else None,
                           "picked": k == pick, "dev_acc": dev.get(k, {}).get("acc", np.nan),
                           "dev_points": dev.get(k, {}).get("points", np.nan),
                           "dev_sharpe_excess": dev.get(k, {}).get("sharpe_excess", np.nan),
                           "dev_t_excess": dev.get(k, {}).get("t_excess", np.nan)} for k in LINES])
    table.to_csv(os.path.join(out, "sealed_lines.csv"), index=False)
    dd = pd.DataFrame({"TS": rows.dates["TS"].to_numpy()[gr.dates], "time": gr.slot, "rows": gr.cnt})
    dd = pd.concat([dd, pd.DataFrame(daily)], axis=1)
    dd.to_csv(os.path.join(out, "sealed_daily.csv"), index=False, float_format="%.6g")
    lines.to_csv(os.path.join(out, "sealed_grid_series.csv"), index=False, float_format="%.6g")
    members.to_csv(os.path.join(out, "sealed_members.csv"), index=False, float_format="%.6g")
    fits.to_csv(os.path.join(out, "sealed_fits.csv"), index=False, float_format="%.6g")
    sub = write_submission(submission, X_test["ROW_ID"].to_numpy(), calls_t)
    tc = pd.DataFrame({"ROW_ID": X_test["ROW_ID"].to_numpy(), "TS": X_test["TS"].to_numpy(),
                       "ALLOCATION": X_test["ALLOCATION"].to_numpy(), "GROUP": X_test["GROUP"].to_numpy(), "s": s_t,
                       "p_yes": p_t, "call": calls_t, "prediction": sub["prediction"].to_numpy()})
    tc.to_csv(os.path.join(out, "sealed_test_calls.csv"), index=False, float_format="%.6g")
    g_t = X_test["GROUP"].to_numpy()
    test = dict(pick=pick, fit=f_t, rows=len(tc), dates=int(tc["TS"].nunique()), file=submission,
                sha=sha256_file(submission), flipped=float(np.mean(calls_t != s_t)), up=float(np.mean(calls_t > 0)),
                by_group={g: (float(np.mean(calls_t[g_t == g] != s_t[g_t == g])), float(np.mean(calls_t[g_t == g] > 0)))
                          for g in md.GROUPS if np.any(g_t == g)})
    secs = clock.time() - t0
    with open(os.path.join(out, REPORT), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(table, pick, bar, test, found, gr, cfg, decisions, choice, fits, secs, dry, hashes, dev_pass,
                       n_dev))
    note(f"wrote {os.path.join(out, REPORT)}")
    failed = [k for k in ("grid", "members") if k in found and not found[k][0]]
    if found.get("probs"):
        failed += [f"probs {tr}" for tr, (n, dmax) in found["probs"].items() if not (n > 0 and dmax < TOLERANCE)]
    if log:
        log("line                   excess Sharpe      t   points  corr. always 1")
        for r in table.to_dict("records"):
            log(f"  {r['line']:22s} {r['sharpe_excess']:+8.2f} {r['t_excess']:+6.2f} {r['points']:+8.2f} "
                f"{r['corr_always1']:8.2f}")
        log(f"pick: {pick or 'none: sign(RET_1)'}; submission {submission} ({len(sub):,} rows)")
        if failed:
            log("checks that failed: " + ", ".join(failed))
    if dry and failed:
        raise AssertionError("the dry run's checks failed: " + ", ".join(failed))
    return table, pick


# ---------------------------------------------------------------- the report

def fmt(x, nd=2, sign=True):
    return md.fmt(x, nd, sign)


def check_line(name, res):
    ok, n, bad = res
    return f"- {name}: {n:,} lines, " + ("all equal." if ok else "differences in " + ", ".join(bad) + ".")


EXAMS = {(True, True): "both", (True, False): "12 Dec only", (False, True): "14-try bar only", (False, False): "none"}


def pair(a, b, pct=False):
    """'dev / sealed' for a table cell: percentages for accuracies, signed numbers otherwise; '-' where missing."""
    f = (lambda x: "-" if x is None or not np.isfinite(x) else f"{x:.2%}") if pct else fmt
    return f"{f(a)} / {f(b)}"


def dev_against_sealed(table, dates, dev_pass=None, dry=False, n_dev=None):
    """The report's stats table: each line on the development walk-forward against the sealed one, side by side, with
    whether each model line survives (the pick's test) and which dev exams it passed."""
    here = "stand-in" if dry else "sealed"

    def need(n):
        return 2 * np.sqrt(252 / n)

    L = ["", f"## Dev against {here}: does each pass survive?", "",
         f"Each line on the development walk-forward (slots 600-2015) and here, side by side (dev / {here}). The model "
         "lines are at their written settings, refitted the same way in both. A model line survives if it passes the "
         "pick's test here: excess Sharpe above 0 and correlation with always 1 under 0.5. Only the pick calls the test "
         "rows.", "",
         f"| line | dev exams passed | accuracy, dev / {here} | points, dev / {here} | excess Sharpe, dev / {here} | "
         f"t, dev / {here} | placebos beaten, {here} | corr. with always 1, {here} | survives |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in table.to_dict("records"):
        model = r["role"] != "yardstick"
        mark = " (pick)" if r["picked"] else " (report only)" if r["role"] == "report only" else ""
        dv = (dev_pass or {}).get(r["line"])
        exams = EXAMS[dv] if model and dv is not None else "-"
        surv = ("**yes**" if r["survives"] else "no") if model else "-"
        L.append(f"| {r['line']}{mark} | {exams} | {pair(r['dev_acc'], r['acc'], pct=True)} | "
                 f"{pair(r['dev_points'], r['points'])} | {pair(r['dev_sharpe_excess'], r['sharpe_excess'])} | "
                 f"{pair(r['dev_t_excess'], r['t_excess'])} | {r['placebos_beaten']:,} of {N_PLACEBOS:,} | "
                 f"{fmt(r['corr_always1'], sign=False)} | {surv} |")
    rep = table[table["role"] != "yardstick"]
    alive = [r["line"] for r in rep.to_dict("records") if r["survives"]]
    L += ["", f"- Survive: {len(alive)} of {len(rep)} model lines" + (f" ({', '.join(alive)})." if alive else "."),
          "- Dev exams passed: the 12 Dec exam (8 logged tries) and the bar over all 14 logged tries (13 Dec). "
          "\"12 Dec only\" failed the 14-try bar; \"14-try bar only\" first ran on 13 Dec.",
          f"- Over {dates:,} graded dates, a t of 2 needs an excess Sharpe of about {fmt(need(dates), sign=False)} "
          "(2 x sqrt(252 / dates))"
          + (f"; over dev's {n_dev:,} it took about {fmt(need(n_dev), sign=False)}" if n_dev else "")
          + (". Here the stand-in is dev slots the fits trained on, so its column means nothing." if dry else
             ". The dev numbers were seen before the freeze; the sealed ones are the test.")]
    return L


def report(table, pick, bar, test, found, gr, cfg, decisions, choice, fits, secs, dry, hashes, dev_pass=None,
           n_dev=None):
    first, last = cfg.decisions()[0], cfg.decisions()[-1]
    if dry:
        title = "# Dry run of the sealed walk-forward (a stand-in, not the sealed block)"
        intro = [f"**A rehearsal.** Dev slots {STAND_IN[0]}-{STAND_IN[1]} were copied to slots "
                 f"{STAND_IN_TO}-{STAND_IN_TO + STAND_IN[1] - STAND_IN[0]} in place of the embargo and the sealed "
                 "block, which were never read. Every number below is dev again (in-sample): it says only that the "
                 "code runs. The submission file is not for submitting. Made by `python sealed.py --dry-run`."]
    else:
        title = "# The sealed walk-forward and step 4's pick"
        intro = ["The embargo and the sealed block, opened once (rule 2) after the freeze. Made by `python sealed.py "
                 "--open-sealed`: every frozen file matched the freeze table in CLAUDE.md"
                 + (f" ({len(hashes)} files)." if hashes else ".")]
    L = [title, ""] + intro + ["",
         f"- Graded on slots {GRADED[0]}-{GRADED[1]}: {len(gr.dates):,} dates, {len(gr.rows):,} rows. Rules: "
         "CLAUDE.md, \"Restart\" (the calendar, \"The models\" and step 4); the choices it leaves open are in "
         "`sealed.py`'s docstring.",
         f"- The pick, locked in before the freeze (step 4): {', '.join(CANDIDATES)} at its written setting "
         f"(penalty 1,000), refitted at the {len(cfg.decisions())} sealed decisions ({first}, "
         f"{first + cfg.step}, ..., {last}), each fit calling the {cfg.step} slots after it.",
         f"- Report only, never picked and with no test calls (Kiran, 13 Dec): {', '.join(REPORTED)}, the other "
         "tries that passed a dev exam, refitted the same way at their written settings (ens_600: the mean of "
         "ridge_600's and hier_600's P). One survives if it passes the pick's test: excess Sharpe above 0 and "
         "correlation with always 1 under 0.5.",
         f"- Yardsticks, never picked: `sign(RET_1)`, always 1, Ball at 1.2 (weighted, stops off, fallback on: books "
         f"from the {len(decisions)} decisions {decisions[0]}-{decisions[-1]}) and the fallback switch alone.",
         "- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252); t: mean / sd x "
         "sqrt(dates). Points: the accuracy minus `sign(RET_1)`'s, x 100.",
         f"- {', '.join(CANDIDATES)} calls the test rows if its excess Sharpe here is above 0 and its correlation "
         "with always 1 is under 0.5. Otherwise the submission is `sign(RET_1)`.", "",
         "## The pick, the report-only tries and the yardsticks", "",
         "| line | accuracy | points | excess Sharpe | t | Sharpe | corr. with always 1 | excess Sharpe by half | "
         "points by group (1/2/3/4) | up calls | flipped | flips right | placebos beaten | survives |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in table.to_dict("records"):
        mark = " (pick)" if r["picked"] else " (report only)" if r["role"] == "report only" else ""
        surv = "-" if r["role"] == "yardstick" else ("yes" if r["survives"] else "no")
        L.append(f"| {r['line']}{mark} | {r['acc']:.2%} | {fmt(r['points'])} | "
                 f"{fmt(r['sharpe_excess'])} | {fmt(r['t_excess'])} | {fmt(r['sharpe'], sign=False)} | "
                 f"{fmt(r['corr_always1'], sign=False)} | "
                 + " / ".join(fmt(r[f"sharpe_excess_half{i}"]) for i in (1, 2)) + " | "
                 + " / ".join(fmt(r[f"points_g{g}"]) for g in md.GROUPS)
                 + f" | {r['up']:.1%} | {r['flipped']:.1%} | "
                 + (f"{r['flips_right']:.1%}" if np.isfinite(r["flips_right"]) else "-")
                 + f" | {r['placebos_beaten']:,} of {N_PLACEBOS:,} | {surv} |")
    cand = table[table["role"] == "candidate"]
    L += ["", f"Halves: slots {HALVES[0][0]}-{HALVES[0][1]} and {HALVES[1][0]}-{HALVES[1][1]}. Placebos beaten "
          f"(information only): of {N_PLACEBOS:,} sign flips of the line's own daily excess per 30-slot block."
          + ("" if len(cand) < 2 else
             f" The candidates' bar, the best of the {len(cand)} under the same flips (its {BEAT}th lowest): "
             f"{fmt(bar)}; " + ", ".join(f"{r['line']} beats {int(r['beats_best_of_candidates']):,}"
                                         for r in cand.to_dict("records")) + "."), "", "## The pick", ""]
    q = [r["line"] for r in cand.to_dict("records") if r["qualifies"]]
    L.append("- Qualifies (excess Sharpe above 0, correlation with always 1 under 0.5): "
             + (", ".join(q) if q else "none") + ".")
    if pick:
        r = table.set_index("line").loc[pick]
        L.append(f"- **The pick: {pick}**, excess Sharpe {fmt(r['sharpe_excess'])} (t {fmt(r['t_excess'])}), "
                 f"{fmt(r['points'])} points over `sign(RET_1)`.")
    else:
        L.append(f"- **{', '.join(CANDIDATES)} does not qualify: the submission is `sign(RET_1)`** (step 4).")
    L += dev_against_sealed(table, len(gr.dates), dev_pass, dry, n_dev)
    L += ["", "## The test", ""]
    f = test["fit"]
    if f is not None:
        L.append(f"- {pick} fitted once more at slot {f.d} on slots {f.lo}-{f.d - 1} ({f.n_train:,} training rows), "
                 "T from that window.")
    L += [f"- {test['rows']:,} test rows on {test['dates']} dates. Calls against `sign(RET_1)`: {test['flipped']:.1%};"
          f" up calls: {test['up']:.1%}. By group (against / up): "
          + "; ".join(f"g{g} {a:.1%} / {u:.1%}" for g, (a, u) in test["by_group"].items()) + ".",
          f"- The file: `{os.path.basename(test['file'])}` (ROW_ID,prediction; 1 up, 0 down; X_test's order), "
          f"SHA-256 {test['sha']}."]
    if not dry:
        L.append("- Kiran submits it and selects it by hand (Submissions tab, \"Select\").")
    if found:
        L += ["", "## Checks against the dev runs", ""]
        dd = found["dev_decisions"]
        L.append(check_line(f"the grid at the dev decisions {dd[0]}-{dd[-1]} against results/grid_series.csv",
                            found["grid"]))
        L.append(check_line("the books' members there against results/books_members.csv (stops not compared)",
                            found["members"]))
        pr = found["probs"]
        if pr is None:
            L.append("- the model lines at decision 2007: no dev run file (cache/models/probs.npz, "
                     "cache/models_extra/probs_extra.npz) to compare with.")
        else:
            L.append(f"- the model lines fitted here at decision {CHECK_DECISION} against the dev runs: "
                     + ", ".join(f"{tr} {n:,} rows, largest difference {dm:.1e}" for tr, (n, dm) in pr.items()) + ".")
    ch = {g: np.bincount(choice[:, g - 1], minlength=3) for g in md.GROUPS}
    L += ["", "## Notes", "",
          "- The fallback switch's choices at the decisions (sign(RET_1) / always 1 / minus sign(RET_1)): "
          + "; ".join(f"g{g} {' / '.join(str(int(v)) for v in c)}" for g, c in ch.items()) + "."]
    if not fits.empty:
        r = fits[fits["try"] == "ridge_600"]
        if len(r):
            L.append("- ridge_600, standardized numbers (median over the sealed decisions): "
                     + ", ".join(f"{n} {r[f'coef_{n}'].median():+.4f}" for n in md.S_NAMES + md.T_NAMES) + ".")
    L += ["", f"Run time: {secs / 60:.1f} min (numpy {np.__version__}, pandas {pd.__version__}). Files: "
          "sealed_lines.csv (each line's numbers), sealed_daily.csv (the graded dates' daily P&L), "
          "sealed_grid_series.csv and sealed_members.csv (the books), sealed_fits.csv (each model fit), "
          "sealed_test_calls.csv (each test row's call)."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main

def dry_run():
    dev = sc.load_dev()
    rows = stand_in(dev)
    del dev
    X_test = pd.read_csv(os.path.join(HERE, DATA[2]))
    run(rows, X_test, DRY_OUT, os.path.join(DRY_OUT, DRY_SUBMISSION), dry=True)


def sealed_run():
    hashes = check_freeze()
    passed = passed_dev_exam()
    if not set(CANDIDATES) <= set(passed):
        raise SystemExit(f"the locked-in pick {CANDIDATES} is not among the 12 Dec dev exam's passes {passed}")
    dp = dev_passes()
    if not all(any(dp.get(t, (False, False))) for t in REPORTED):
        raise SystemExit(f"a report-only line passed no dev exam: {[t for t in REPORTED if not any(dp.get(t, ()))]}")
    rows = load_all()
    X_test = pd.read_csv(os.path.join(HERE, DATA[2]))
    run(rows, X_test, OUT, os.path.join(HERE, SUBMISSION), hashes=hashes)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--hashes", action="store_true", help="print the SHA-256 of every frozen file")
    what.add_argument("--dry-run", action="store_true", help="the rehearsal on a stand-in (no sealed rows)")
    what.add_argument("--open-sealed", action="store_true", help="the sealed run, once, after the freeze")
    a = ap.parse_args()
    if a.hashes:
        for name, h in hash_table().items():
            print(f"{h}  {name}")
    elif a.dry_run:
        dry_run()
    else:
        sealed_run()
