"""Step 3 of the restart, v2 (CLAUDE.md, "Restart", step 3): the books, on the development walk-forward.

    python books.py   -> results/books_walks.csv, results/books_luck.csv, results/books_daily.csv,
                         results/books_members.csv, results/books_report.md

Dev rows only (slots 0-2015), graded on slots 600-2015. It reads step 2's settings (results/grid_series.csv and,
for the 10 coin-flip copies, results/grid_copies.csv); X = 90% comes from the agreement table (agreement.py).

At each of the 68 decisions (slots 600, 621, ..., 2007), for the real series and for each copy, in each unit
(A: all groups; B: each group with a full window) and at each floor (1.5 and 1.2):
1. Rank the series with a setting by net survivor share.
2. Join: in rank order, a series is skipped if its calls agree with a member's on more than 90% of the rows both
   vote on in the window (no targets).
3. Hold: each member keeps its setting for the 126 slots from the decision; its stops follow its own P&L.
Then each version (A or B; K = 3, 5 or uncapped: the first K that joined) under each of the 24 combinations (floor
x voting x stops x fallback) is walked forward. On each row the live books' votes (up to six, each in [-1, 1]) are
summed and the call is their sign; no vote, or a tie, gives the fallback: sign(RET_1), or with the switch on, the
group's fallback from the latest decision. A date's P&L is 2 x (accuracy - 0.5); the excess is that minus
sign(RET_1)'s on the same date.

Luck, four ways, for every real version and combination: none (excess Sharpe above 0); the luck test (its excess
Sharpe beats 9 of the 10 copies' in the same version and combination); the t-stat of its daily excess (at least
2); the placebo (its excess Sharpe beats 95 of 100 placebos: its own daily excess with the sign flipped at random
per 30-slot block). Each way's false-pass rate: the share of 100 other placebos (books with no edge) it passes.

Choices CLAUDE.md leaves open (DEFAULT):
- Rank order, agreement with no shared row, and sign(RET_1) on a flat or missing RET_1: as in agreement.py. The
  reverse call is up there too (a vote of 0 calls 1, as in scoring.py).
- Joining compares counts: a series is skipped if 100 x (same calls) > 90 x (rows both vote on).
- Stops run by slot, since 30 slots hold two dates. A member's own P&L (its full vote over its unit's rows, as in
  step 2) is added up from 0, slot by slot. After the first slot at whose end it stands at least 1.5 swings below
  its running high (the start counting as a high), its weight is halved; after the first at 2.5, it is out.
  Halved stays halved. 1 swing = step 2's daily sd of its setting x sqrt(126).
- Ranked: the deciding member is the voting one with the highest floor (a halved member: half its floor); equal
  floors go to the earlier-ranked one.
- The live books' votes summed count as a tie within 1e-9 of 0 (sums of fractions).
- The fallback switch's own Sharpe: mean / sd (ddof 1) x sqrt(252) of the call's daily own P&L over the group's
  dates in the window. Each decision's choice holds until the next decision (the last until slot 2015).
- An excess that is 0 on every date (the version makes sign(RET_1)'s call on every row) has Sharpe 0 and t 0.
- Placebo blocks: each graded date's slot // 30, as in step 2's copies. The placebos that test a version use seed
  30, the no-edge books for the false-pass rates seed 31; every version and combination shares them.
- Thirds of the graded slots: 600-1071, 1072-1543 and 1544-2015.
"""
from __future__ import annotations

import os
import time as clock
from dataclasses import dataclass

import numpy as np
import pandas as pd

import agreement as ag
import features as ft
import grid
import scoring as sc
import screen as scr

OUT = grid.OUT
X_PCT = 90
KS = (3, 5, None)
HOLD = 126
VOTINGS = ("equal", "weighted", "ranked")
HALVE_AT, OUT_AT = 1.5, 2.5
TIE = 1e-9
N_PLACEBOS, PLACEBO_SEED, NULL_SEED = 100, 30, 31
LUCK_BEAT, PLACEBO_BEAT, T_MIN = 9, 95, 2.0
BLOCK = scr.BLOCK
THIRDS = ((600, 1071), (1072, 1543), (1544, 2015))
ANNUAL = sc.ANNUAL
RULES = ("none", "luck", "t", "placebo")
FALLBACK_NAMES = ("sign(RET_1)", "always 1", "minus sign(RET_1)")


def vname(kind, k):
    """A version's name: A3, A5, Aall (uncapped), B3, B5, Ball."""
    return f"{kind}{k if k else 'all'}"


VERSIONS = tuple(vname(kind, k) for kind in ("A", "B") for k in KS)


def walk_key(version, floor, voting, stops, fallback):
    return f"{version}_{grid.TAGS[floor]}_{voting}_s{int(stops)}_f{int(fallback)}"


# ---------------------------------------------------------------- calls

def reverse_calls(ret1):
    """minus sign(RET_1) as calls: down where RET_1 is above 0, else up (0 or missing: a vote of 0 calls 1)."""
    return np.where(np.asarray(ret1, dtype=float) > 0, -1, 1).astype(np.int8)


def setting_calls(cols, defs, line, tag, rows, signs=None, level=None, c=-1):
    """A series' calls at its setting (a grid line) on the given rows: +1 or -1 where it votes, 0 elsewhere. For
    copy c (0-9) the feature is flipped by the copy's signs and the partner kept, as in grid.Source."""
    fcol, pcol = line[f"feature_col_{tag}"], line[f"partner_col_{tag}"]
    x = cols[fcol][rows]
    if c >= 0:
        x = 0.5 + signs[level[fcol]][c, rows] * (x - 0.5)
    if isinstance(pcol, str) and pcol:
        x = grid.combine(x, cols[pcol][rows], defs[line["series"]].form)
    return ag.calls_at(x, float(line[f"t_{tag}"]), 1 if line[f"direction_{tag}"] == "momentum" else -1)


def join(calls_of, n, x_pct=X_PCT):
    """The members, as positions 0 .. n - 1 in rank order: a series joins unless its calls agree with a member's on
    more than x_pct% of the rows both vote on (no shared row: it joins). calls_of(i) gives series i's calls."""
    members, held = [], []
    for i in range(n):
        ci = calls_of(i)
        vi = ci != 0
        for cm in held:
            both = vi & (cm != 0)
            nb = int(np.count_nonzero(both))
            if nb and 100 * int(np.count_nonzero(ci[both] == cm[both])) > x_pct * nb:
                break
        else:
            members.append(i)
            held.append(ci)
    return members


# ---------------------------------------------------------------- stops

def own_pnl_slots(calls, bet, row_pos, n_unit, date_slot):
    """Each member's own P&L per slot of a hold: per date, its calls x bets summed over the unit's rows and divided
    by the unit's rows that date (step 2's own P&L), then summed per slot. calls (members, rows); row_pos: each
    row's date, counted from the hold's first date; n_unit: the unit's rows on each hold date; date_slot: each hold
    date's slot, counted from the hold's first slot. Returns (members, slots)."""
    nd = len(n_unit)
    ns = int(np.max(date_slot)) + 1 if nd else 0
    out = np.zeros((calls.shape[0], ns))
    for m in range(calls.shape[0]):
        p = np.bincount(row_pos, weights=calls[m] * bet, minlength=nd)
        p = np.divide(p, n_unit, out=np.zeros(nd), where=n_unit > 0)
        out[m] = np.bincount(date_slot, weights=p, minlength=ns)
    return out


def stop_slots(p_slot, swing, first_slot):
    """(halved after, out after): the first slot at whose end the member's own P&L, added up from 0, stands at least
    1.5 (2.5) swings below its running high, the start counting as a high; inf if never. p_slot: its own P&L per
    slot from first_slot on."""
    cum = np.cumsum(p_slot)
    dd = np.maximum.accumulate(np.maximum(cum, 0.0)) - cum

    def first(level):
        hit = np.flatnonzero(dd >= level * swing)
        return float(first_slot + hit[0]) if hit.size else np.inf
    return first(HALVE_AT), first(OUT_AT)


def stop_factors(row_slot, t_half, t_out):
    """(members, rows): 1 up to and including the slot it is halved after, 0.5 after it, 0 after the out slot."""
    s = np.asarray(row_slot, dtype=float)[None, :]
    return np.where(s > np.asarray(t_out)[:, None], 0.0, np.where(s > np.asarray(t_half)[:, None], 0.5, 1.0))


# ---------------------------------------------------------------- votes

def book_vote(calls, floors, voting, factors=None):
    """A book's vote on each row, in [-1, 1]. calls (members, rows) of -1, 0, +1 in join order; floors (members,);
    factors (members, rows) of 1, 0.5 or 0 from the stops, or None. Equal and weighted: the members' votes x
    factors summed and divided by the total weight at the decision (equal: the member count). Ranked: the voting
    member with the highest floor (x factor) decides, with its vote x factor."""
    c = calls.astype(np.float64)
    f = np.ones_like(c) if factors is None else factors
    floors = np.asarray(floors, dtype=float)
    if voting == "equal":
        return (c * f).sum(axis=0) / len(floors)
    if voting == "weighted":
        return (floors[:, None] * c * f).sum(axis=0) / floors.sum()
    if voting == "ranked":
        key = np.where((calls != 0) & (f > 0), floors[:, None] * f, -np.inf)
        j = np.argmax(key, axis=0)                                  # first of the highest: the earlier-ranked
        at = np.arange(calls.shape[1])
        return np.where(np.isfinite(key[j, at]), c[j, at] * f[j, at], 0.0)
    raise ValueError(f"unknown voting {voting!r}")


def calls_from_total(total, fallback):
    """The call: the sign of the live books' votes summed; the fallback where it is 0 (no vote, or a tie)."""
    return np.where(np.abs(total) > TIE, np.sign(total), fallback).astype(np.int8)


# ---------------------------------------------------------------- the fallback switch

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
    """Sharpe and t of each row of E (series, dates), as sharpe_t."""
    E = np.asarray(E, dtype=float)
    m, sd = E.mean(axis=1), E.std(axis=1, ddof=1)
    ok = sd > 1e-15
    sr = np.where(ok, m / np.where(ok, sd, 1.0), 0.0)
    return sr * np.sqrt(ANNUAL), sr * np.sqrt(E.shape[1])


def fallback_choices(fr, date, group, bet, calls3):
    """Per decision and group (columns 0-3): 0, 1 or 2 for calls3's sign(RET_1), always 1 and minus sign(RET_1):
    the highest own Sharpe on the group's rows in the window (ties: in that order); 0 without a full window."""
    out = np.zeros((len(fr.decisions), 4), dtype=np.int8)
    for w in range(len(fr.decisions)):
        lo, hi = int(fr.lo[w]), int(fr.hi[w])
        inside = (date >= lo) & (date < hi)
        for g in (1, 2, 3, 4):
            if not fr.active[str(g)][w]:
                continue
            rows = np.flatnonzero(inside & (group == g))
            n = fr.rows[str(g)][lo:hi]
            keep = n > 0
            best, pick = -np.inf, 0
            for i, calls in enumerate(calls3):
                p = np.bincount(date[rows] - lo, weights=calls[rows] * bet[rows], minlength=hi - lo)[keep] / n[keep]
                s = sharpe_t(p)[0]
                if s > best:
                    best, pick = s, i
            out[w, g - 1] = pick
    return out


def fallback_calls(choice, decisions, slot, group, calls3):
    """Each row's fallback with the switch on: its group's choice at the latest decision at or before its slot
    (sign(RET_1) before the first decision)."""
    w = np.searchsorted(np.asarray(decisions), slot, side="right") - 1
    pick = np.where(w >= 0, choice[np.maximum(w, 0), np.asarray(group) - 1], 0)
    return np.choose(pick, calls3).astype(np.int8)


# ---------------------------------------------------------------- phase 1: the books

@dataclass
class Book:
    """One book: its members' calls on its unit's hold rows (join order), their floors and stop slots."""
    w: int
    unit: str
    calls: np.ndarray
    floors: np.ndarray
    t_half: np.ndarray
    t_out: np.ndarray


def build_books(fr, slot, group, date, bet, lines_by, sources, cols, defs, level=None, signs=None, f22=None,
                uses22=frozenset(), hold=HOLD, x_pct=X_PCT, log=print):
    """Every book, for each source (-1 real, 0-9 copies) and floor. lines_by: {decision: {(source, unit): grid
    lines}}. f22(d) gives feature 22 for decision d (only called where a line uses it). Returns (books
    {(source, tag): [Book]}, hold rows {(decision index, unit): rows}, the real books' member lines)."""
    books = {(c, grid.TAGS[F]): [] for c in sources for F in grid.FLOORS}
    hold_rows, members = {}, []
    dt = fr.date_time
    t0 = clock.time()
    for w, d in enumerate(fr.decisions):
        d = int(d)
        here = lines_by.get(d, {})
        if f22 is not None and any(df["series"].isin(uses22).any() for df in here.values()):
            cols["f22"] = f22(d)
        win_all = np.flatnonzero((slot >= d - fr.window) & (slot < d))
        hold_all = np.flatnonzero((slot >= d) & (slot < d + hold))
        d0, d1 = int(np.searchsorted(dt, d, "left")), int(np.searchsorted(dt, d + hold, "left"))
        for unit in grid.UNITS:
            if not fr.active[unit][w]:
                continue
            g = None if unit == "all" else int(unit)
            win = win_all if g is None else win_all[group[win_all] == g]
            rows = hold_all if g is None else hold_all[group[hold_all] == g]
            hold_rows[(w, unit)] = rows
            row_pos, n_unit, date_slot = date[rows] - d0, fr.rows[unit][d0:d1], dt[d0:d1] - d
            for c in sources:
                df = here.get((c, unit))
                if df is None:
                    continue
                for F in grid.FLOORS:
                    tag = grid.TAGS[F]
                    recs = ag.rank_order(df, tag).to_dict("records")
                    if not recs:
                        continue
                    mem = join(lambda i: setting_calls(cols, defs, recs[i], tag, win, signs, level, c), len(recs),
                               x_pct)
                    ml = [recs[i] for i in mem]
                    calls = np.stack([setting_calls(cols, defs, r, tag, rows, signs, level, c) for r in ml])
                    floors = np.array([float(r[f"floor_{tag}"]) for r in ml])
                    swing = np.array([float(r[f"sd_daily_{tag}"]) for r in ml]) * np.sqrt(hold)
                    P = own_pnl_slots(calls, bet[rows], row_pos, n_unit, date_slot)
                    stops = [stop_slots(P[m], swing[m], d) for m in range(len(ml))]
                    books[(c, tag)].append(Book(w, unit, calls, floors, np.array([s[0] for s in stops]),
                                                np.array([s[1] for s in stops])))
                    if c < 0:
                        for pos, (r, (a, b)) in enumerate(zip(ml, stops), 1):
                            members.append(dict(
                                decision=d, unit=unit, floor=F, position=pos, of=len(ml), series=r["series"],
                                kind=r["kind"], feature_col=r[f"feature_col_{tag}"],
                                partner_col=r[f"partner_col_{tag}"], t=r[f"t_{tag}"],
                                direction=r[f"direction_{tag}"], share=r[f"share_{tag}"],
                                floor_sharpe=r[f"floor_{tag}"], sharpe=r[f"sharpe_{tag}"],
                                sd_daily=r[f"sd_daily_{tag}"], halved_after=a, out_after=b))
        if log and ((w + 1) % 17 == 0 or w + 1 == len(fr.decisions)):
            log(f"  books: {w + 1}/{len(fr.decisions)} decisions, {clock.time() - t0:.0f} s")
    return books, hold_rows, members


# ---------------------------------------------------------------- phase 2: the walks

def totals_for(books, hold_rows, slot, n_rows):
    """For one source and floor: the live books' votes summed on each row, per (version, voting, stops)."""
    tot = {(v, vt, s): np.zeros(n_rows) for v in VERSIONS for vt in VOTINGS for s in (False, True)}
    for bk in books:
        kind = "A" if bk.unit == "all" else "B"
        rows = hold_rows[(bk.w, bk.unit)]
        m = len(bk.floors)
        fac = stop_factors(slot[rows], bk.t_half, bk.t_out)
        for stops in (False, True):
            done = {}
            for k in KS:
                kk = m if k is None else min(k, m)
                if kk not in done:
                    f = fac[:kk] if stops else None
                    done[kk] = {vt: book_vote(bk.calls[:kk], bk.floors[:kk], vt, f) for vt in VOTINGS}
                for vt in VOTINGS:
                    tot[(vname(kind, k), vt, stops)][rows] += done[kk][vt]
    return tot


class Grader:
    """The graded rows (slot `start` on) and their dates: each date's P&L from one call per row."""

    def __init__(self, date, slot, bet, group, date_time, start):
        self.rows = np.flatnonzero(np.asarray(slot) >= start)
        self.d = np.asarray(date)[self.rows]
        self.n_dates = len(date_time)
        cnt = np.bincount(self.d, minlength=self.n_dates)
        self.dates = np.flatnonzero(cnt > 0)
        self.cnt = cnt[self.dates]
        self.bet = np.asarray(bet, dtype=float)[self.rows]
        self.group = np.asarray(group)[self.rows]
        self.slot = np.asarray(date_time)[self.dates]

    def daily(self, calls):
        c = np.asarray(calls, dtype=float)[self.rows]
        return np.bincount(self.d, weights=c * self.bet, minlength=self.n_dates)[self.dates] / self.cnt


def walk_metrics(gr, calls, total, base, base_daily, a1_daily):
    """A walk's numbers on the graded rows: accuracy and its excess over base, the Sharpe and t of the daily
    excess, by third, the excess accuracy per group, the correlation of the daily P&L with always 1's, and the
    shares of rows with a vote and with a call against base. Returns (numbers, daily P&L, daily excess)."""
    p = gr.daily(calls)
    e = p - base_daily
    sh, t = sharpe_t(e)
    c = np.asarray(calls)[gr.rows]
    b = np.asarray(base)[gr.rows]
    right, base_right = c * gr.bet > 0, b * gr.bet > 0
    out = dict(acc=float(right.mean()), acc_excess=float(right.mean() - base_right.mean()), sharpe_excess=sh,
               t_excess=t, sharpe=sharpe_t(p)[0], corr_always1=float(np.corrcoef(p, a1_daily)[0, 1]),
               voted=float((np.abs(np.asarray(total)[gr.rows]) > TIE).mean()), against=float((c != b).mean()))
    for i, (a, z) in enumerate(THIRDS, 1):
        m = (gr.slot >= a) & (gr.slot <= z)
        out[f"sharpe_excess_third{i}"] = sharpe_t(e[m])[0]
    for g in (1, 2, 3, 4):
        m = gr.group == g
        out[f"acc_excess_g{g}"] = float(right[m].mean() - base_right[m].mean()) if m.any() else np.nan
    return out, p, e


# ---------------------------------------------------------------- luck

def placebo_signs(blocks, n, seed):
    """n sign patterns (+1 or -1) over the graded dates, one per 30-slot block."""
    u, inv = np.unique(np.asarray(blocks), return_inverse=True)
    rng = np.random.default_rng(seed)
    return np.where(rng.random((n, len(u))) < 0.5, -1.0, 1.0)[:, inv]


def luck_rules(sharpe, t, copy_sharpes, placebo_sharpes):
    """Whether a book passes each way: none, the luck test (beats 9 of its copies), t of at least 2, the placebo
    (beats 95 of 100)."""
    return dict(none=bool(sharpe > 0), luck=bool(np.sum(sharpe > copy_sharpes) >= LUCK_BEAT),
                t=bool(t >= T_MIN), placebo=bool(np.sum(sharpe > placebo_sharpes) >= PLACEBO_BEAT))


def judge(walks, excess, date_slot):
    """The four ways for each real walk, and each way's false-pass rate on 100 no-edge books (placebos of its own
    daily excess, seed 31). The luck test compares with the 10 copies' walks of the same version and combination."""
    blocks = np.asarray(date_slot) // BLOCK
    P = placebo_signs(blocks, N_PLACEBOS, PLACEBO_SEED)
    Q = placebo_signs(blocks, N_PLACEBOS, NULL_SEED)
    cop = {k: g["sharpe_excess"].to_numpy() for k, g in walks[walks["source"] >= 0].groupby("key")}
    lines = []
    for r in walks[walks["source"] < 0].itertuples(index=False):
        e = excess[r.key]
        cs = cop.get(r.key, np.zeros(0))
        ps = sharpe_rows(P * e)[0]
        qs, qt = sharpe_rows(Q * e)
        passes = luck_rules(r.sharpe_excess, r.t_excess, cs, ps)
        false = [luck_rules(qs[i], qt[i], cs, ps) for i in range(len(qs))]
        lines.append(dict(key=r.key, version=r.version, floor=r.floor, voting=r.voting, stops=r.stops,
                          fallback=r.fallback, sharpe_excess=r.sharpe_excess, t_excess=r.t_excess,
                          acc_excess=r.acc_excess,
                          copies_best=float(cs.max()) if cs.size else np.nan,
                          copies_bar=float(np.sort(cs)[-(len(cs) - LUCK_BEAT + 1)]) if cs.size >= LUCK_BEAT else np.nan,
                          copies_median=float(np.median(cs)) if cs.size else np.nan,
                          placebo_bar=float(np.sort(ps)[PLACEBO_BEAT - 1]),
                          **{f"pass_{k}": passes[k] for k in RULES},
                          **{f"false_{k}": float(np.mean([f[k] for f in false])) for k in RULES}))
    return pd.DataFrame(lines)


# ---------------------------------------------------------------- the main run

def main(out=OUT):
    t0 = clock.time()
    dev = sc.load_dev()
    X = dev.X
    slot = X["time"].to_numpy().astype(np.int64)
    group = np.asarray(dev.group, dtype=np.int64)
    date = np.asarray(dev.date, dtype=np.int64)
    F, cat = ft.compute_all(X)
    defs = {s.sid: s for s in grid.step1_series(pd.read_csv(os.path.join(OUT, "screen_singles.csv")),
                                               pd.read_csv(os.path.join(OUT, "screen_pairs_written.csv")),
                                               pd.read_csv(os.path.join(OUT, "screen_pairs_sweep.csv")), cat)}
    read = dict(keep_default_na=False, na_values=[""])
    lines = pd.concat([pd.read_csv(os.path.join(OUT, "grid_series.csv"), **read),
                       pd.read_csv(os.path.join(OUT, "grid_copies.csv"), **read)], ignore_index=True)
    tags = [grid.TAGS[f] for f in grid.FLOORS]
    lines = lines[(lines[[f"share_{t}" for t in tags]] > 0).any(axis=1)].copy()
    lines["unit"] = lines["unit"].astype(str)
    names = set()
    for t in tags:
        for col in (f"feature_col_{t}", f"partner_col_{t}"):
            names |= {v for v in lines[col].dropna().unique() if isinstance(v, str) and v}
    names.discard("f22")
    cols = {n: F[n].to_numpy(dtype=float) for n in sorted(names)}
    del F
    level = dict(zip(cat["name"], cat["level"]))
    level["f22"] = "row"
    fr = grid.Frame(date, group, dev.y, dev.dates["time"].to_numpy())
    signs = grid.flip_signs(X["ALLOCATION"].to_numpy(), group, slot, grid.N_COPIES, grid.SEED)
    sources = [-1] + list(range(grid.N_COPIES))
    lines_by = {}
    for (c, d, u), df in lines.groupby(["copy", "decision", "unit"], sort=False):
        lines_by.setdefault(int(d), {})[(int(c), str(u))] = df
    uses22 = frozenset(s for s, g in defs.items() if g.uses_22)
    base = ag.ret1_calls(X["RET_1"].to_numpy(dtype=float))
    calls3 = (base, np.ones(len(base), dtype=np.int8), reverse_calls(X["RET_1"].to_numpy(dtype=float)))
    bet = fr.bet
    choice = fallback_choices(fr, date, group, bet, calls3)
    fallbacks = (base, fallback_calls(choice, fr.decisions, slot, group, calls3))
    print(f"setup {clock.time() - t0:.0f} s: {len(lines):,} grid lines with a setting, {len(cols)} columns, "
          f"{len(sources)} sources", flush=True)

    books, hold_rows, members = build_books(
        fr, slot, group, date, bet, lines_by, sources, cols, defs, level, signs,
        f22=lambda d: grid.f22_for_decision(X, dev.target, slot, d), uses22=uses22)
    print(f"books built, {clock.time() - t0:.0f} s", flush=True)

    gr = Grader(date, slot, bet, group, fr.date_time, int(fr.decisions[0]))
    base_daily, a1_daily = gr.daily(base), gr.daily(calls3[1])
    walks, daily, excess = [], {}, {}
    n_rows = len(slot)
    for c in sources:
        for F_ in grid.FLOORS:
            tot = totals_for(books[(c, grid.TAGS[F_])], hold_rows, slot, n_rows)
            for (ver, vt, st), total in tot.items():
                for fb, fcalls in zip((False, True), fallbacks):
                    m, p, e = walk_metrics(gr, calls_from_total(total, fcalls), total, base, base_daily, a1_daily)
                    key = walk_key(ver, F_, vt, st, fb)
                    walks.append(dict(source=c, key=key, version=ver, floor=F_, voting=vt, stops=st, fallback=fb,
                                      books=sum(1 for b in books[(c, grid.TAGS[F_])]
                                                if (b.unit == "all") == ver.startswith("A")), **m))
                    if c < 0:
                        daily[key], excess[key] = p, e
            del tot
        print(f"  walks: source {c} done, {clock.time() - t0:.0f} s", flush=True)
    walks = pd.DataFrame(walks)
    luck = judge(walks, excess, gr.slot)

    yard = yardsticks(gr, calls3, fallbacks[1], base, base_daily, a1_daily, choice, fr)
    os.makedirs(out, exist_ok=True)
    walks.to_csv(os.path.join(out, "books_walks.csv"), index=False, float_format="%.6g")
    luck.to_csv(os.path.join(out, "books_luck.csv"), index=False, float_format="%.6g")
    pd.DataFrame(members).to_csv(os.path.join(out, "books_members.csv"), index=False, float_format="%.6g")
    dd = pd.DataFrame({"TS": dev.dates["TS"].to_numpy()[gr.dates], "time": gr.slot, "sign_ret1": base_daily,
                       "always_1": a1_daily, "fallback_switch_alone": gr.daily(fallbacks[1])})
    dd = pd.concat([dd, pd.DataFrame(daily)], axis=1)
    dd.to_csv(os.path.join(out, "books_daily.csv"), index=False, float_format="%.6g")
    secs = clock.time() - t0
    with open(os.path.join(out, "books_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(walks, luck, yard, pd.DataFrame(members), secs))
    best = luck.sort_values("sharpe_excess", ascending=False).head(5)
    print("best excess Sharpe (real):", "; ".join(f"{r.key} {r.sharpe_excess:+.2f}" for r in best.itertuples()))
    print("passes (of 144): " + ", ".join(f"{k} {int(luck[f'pass_{k}'].sum())}" for k in RULES)
          + " | false-pass rates: " + ", ".join(f"{k} {luck[f'false_{k}'].mean():.1%}" for k in RULES))
    print(f"wrote {os.path.join(out, 'books_report.md')} ({secs / 60:.1f} min)")


def yardsticks(gr, calls3, fb_on, base, base_daily, a1_daily, choice, fr):
    """sign(RET_1), always 1 and the fallback switch alone on the graded rows, and the fallback choices."""
    out = dict(dates=len(gr.dates), rows=len(gr.rows), lines=[])
    for name, calls in (("sign(RET_1)", base), ("always 1", calls3[1]), ("minus sign(RET_1)", calls3[2]),
                        ("fallback switch alone", fb_on)):
        m, p, e = walk_metrics(gr, calls, np.zeros(len(base)), base, base_daily, a1_daily)
        thirds = [sharpe_t(p[(gr.slot >= a) & (gr.slot <= z)])[0] for a, z in THIRDS]
        out["lines"].append(dict(name=name, acc=m["acc"], sharpe=m["sharpe"], sharpe_excess=m["sharpe_excess"],
                                 thirds=thirds, thirds_excess=[m[f"sharpe_excess_third{i}"] for i in (1, 2, 3)],
                                 groups=[m[f"acc_excess_g{g}"] for g in (1, 2, 3, 4)]))
    out["choice"] = {g: [int(np.sum(choice[fr.active[str(g)], g - 1] == i)) for i in range(3)] + [
        int(np.sum(~fr.active[str(g)]))] for g in (1, 2, 3, 4)}
    return out


# ---------------------------------------------------------------- the report

def marks(r):
    return ("L" if r.pass_luck else "") + ("T" if r.pass_t else "") + ("P" if r.pass_placebo else "")


def report(walks, luck, yard, members, secs):
    L = ["# Restart, step 3: the books on the development walk-forward", "",
         f"Dev only, graded on slots 600-2015 ({yard['dates']:,} dates, {yard['rows']:,} rows). Rules: CLAUDE.md, "
         "\"Restart\", step 3, with X = 90%; the choices it leaves open are in `books.py`'s docstring. Made by "
         "`python books.py`.", "",
         "- Excess: the daily P&L minus `sign(RET_1)`'s. Excess Sharpe: its mean / sd x sqrt(252). Points: the "
         "accuracy minus `sign(RET_1)`'s, x 100.",
         "- Versions: A (one book for all groups) or B (one per group), with K = 3, 5 or all (uncapped).",
         "- Marks: L passes the luck test (beats 9 of its 10 coin-flip copies), T has t of at least 2, P beats 95 of "
         "100 placebos. A positive number passes \"none\".", ""]
    L += ["## Yardsticks on the graded slots", "",
          "| call | accuracy | Sharpe | thirds | excess Sharpe | excess by third | points by group (1/2/3/4) |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for y in yard["lines"]:
        L.append(f"| {y['name']} | {y['acc']:.2%} | {y['sharpe']:.2f} | "
                 + " / ".join(f"{v:.2f}" for v in y["thirds"]) + f" | {y['sharpe_excess']:+.2f} | "
                 + " / ".join(f"{v:+.2f}" for v in y["thirds_excess"]) + " | "
                 + " / ".join(f"{100 * v:+.2f}" for v in y["groups"]) + " |")
    L += ["", "The fallback switch's choices, decisions per group (sign(RET_1) / always 1 / minus sign(RET_1) / no "
          "full window): " + "; ".join(f"g{g} {' / '.join(str(v) for v in c)}" for g, c in yard["choice"].items()),
          ""]
    for F_ in sorted(luck["floor"].unique(), reverse=True):
        L += [f"## Excess Sharpe at floor {F_} (marks: L luck test, T t-stat, P placebo)", "",
              "| voting | stops | fallback | " + " | ".join(VERSIONS) + " |",
              "| --- | --- | --- | " + " | ".join("---" for _ in VERSIONS) + " |"]
        s = luck[luck["floor"] == F_]
        for vt in VOTINGS:
            for st in (False, True):
                for fb in (False, True):
                    row = s[(s["voting"] == vt) & (s["stops"] == st) & (s["fallback"] == fb)].set_index("version")
                    L.append(f"| {vt} | {'on' if st else 'off'} | {'on' if fb else 'off'} | " + " | ".join(
                        f"{row.loc[v, 'sharpe_excess']:+.2f} {marks(row.loc[v])}".rstrip() for v in VERSIONS) + " |")
        L.append("")
    for F_ in sorted(luck["floor"].unique(), reverse=True):
        L += [f"## Points over `sign(RET_1)` at floor {F_}", "",
              "| voting | stops | fallback | " + " | ".join(VERSIONS) + " |",
              "| --- | --- | --- | " + " | ".join("---" for _ in VERSIONS) + " |"]
        s = luck[luck["floor"] == F_]
        for vt in VOTINGS:
            for st in (False, True):
                for fb in (False, True):
                    row = s[(s["voting"] == vt) & (s["stops"] == st) & (s["fallback"] == fb)].set_index("version")
                    L.append(f"| {vt} | {'on' if st else 'off'} | {'on' if fb else 'off'} | "
                             + " | ".join(f"{100 * row.loc[v, 'acc_excess']:+.2f}" for v in VERSIONS) + " |")
        L.append("")
    L += ["## The four ways to judge luck", "",
          "Passes: real versions and combinations that pass (of 144; at floor 1.5 / 1.2). False-pass rate: the share "
          "of no-edge books (100 placebos of each real book's own daily excess) that the way passes, averaged over "
          "the 144 (lowest and highest in brackets).", "",
          "| way | passes | at 1.5 / 1.2 | false-pass rate |", "| --- | --- | --- | --- |"]
    for k in RULES:
        p = luck[f"pass_{k}"]
        fpr = luck[f"false_{k}"]
        L.append(f"| {k} | {int(p.sum())} | {int(p[luck['floor'] == 1.5].sum())} / "
                 f"{int(p[luck['floor'] == 1.2].sum())} | {fpr.mean():.1%} ({fpr.min():.0%}-{fpr.max():.0%}) |")
    L += ["", f"The luck test's bar (the copies' second-best excess Sharpe): median {luck['copies_bar'].median():+.2f}"
          f" (range {luck['copies_bar'].min():+.2f} to {luck['copies_bar'].max():+.2f}). The placebo's bar (its 95th "
          f"placebo): median {luck['placebo_bar'].median():+.2f}.", ""]
    real = walks[walks["source"] < 0].set_index("key")
    top = luck.sort_values("sharpe_excess", ascending=False).head(12)
    L += ["## The best twelve (real), over time and by group", "",
          "| version | combination | excess Sharpe | t | points | by third | points by group (1/2/3/4) | corr. with "
          "always 1 | rows voted | rows against `sign(RET_1)` | ways passed |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in top.itertuples():
        w = real.loc[r.key]
        ways = ", ".join(k for k in RULES if getattr(r, f"pass_{k}"))
        L.append(f"| {r.version} | {r.floor} {r.voting}, stops {'on' if r.stops else 'off'}, fallback "
                 f"{'on' if r.fallback else 'off'} | {r.sharpe_excess:+.2f} | {r.t_excess:+.2f} | "
                 f"{100 * r.acc_excess:+.2f} | " + " / ".join(f"{w[f'sharpe_excess_third{i}']:+.2f}" for i in (1, 2, 3))
                 + " | " + " / ".join(f"{100 * w[f'acc_excess_g{g}']:+.2f}" for g in (1, 2, 3, 4))
                 + f" | {w['corr_always1']:.2f} | {w['voted']:.0%} | {w['against']:.1%} | {ways or '-'} |")
    cop = walks[walks["source"] >= 0]
    L += ["", "## The coin-flip copies' books (10 per version and combination)", "",
          "| version | floor | median excess Sharpe | best | share above 0 | median points |",
          "| --- | --- | --- | --- | --- | --- |"]
    for v in VERSIONS:
        for F_ in sorted(cop["floor"].unique(), reverse=True):
            s = cop[(cop["version"] == v) & (cop["floor"] == F_)]
            L.append(f"| {v} | {F_} | {s['sharpe_excess'].median():+.2f} | {s['sharpe_excess'].max():+.2f} | "
                     f"{(s['sharpe_excess'] > 0).mean():.0%} | {100 * s['acc_excess'].median():+.2f} |")
    if not members.empty:
        L += ["", "## What the real books hold", "",
              "| unit | floor | books | members (median, uncapped) | most often first | most often held | halved | out |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for u in grid.UNITS:
            for F_ in sorted(members["floor"].unique(), reverse=True):
                m = members[(members["unit"] == u) & (members["floor"] == F_)]
                if m.empty:
                    continue
                per = m.groupby("decision")["of"].first()
                first = m[m["position"] == 1]["series"].value_counts().head(3)
                held = m["series"].value_counts().head(4)
                L.append(f"| {u} | {F_} | {len(per)} | {per.median():.0f} | "
                         + ", ".join(f"{s} {n}" for s, n in first.items()) + " | "
                         + ", ".join(f"{s} {n}" for s, n in held.items()) + " | "
                         + f"{np.isfinite(m['halved_after']).mean():.0%} | {np.isfinite(m['out_after']).mean():.0%} |")
    L += ["", f"Run time: {secs / 60:.1f} min. Files: results/books_walks.csv (every walk, real and copies), "
          "results/books_luck.csv (the four ways per real walk), results/books_daily.csv (daily P&L of the real walks "
          "and the yardsticks), results/books_members.csv (the real books' members)."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
