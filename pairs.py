"""Step 3 of the plan: the written pairs P1-P5, then the sweep of every voting feature with and without
every conditioner. These rules were written on 7 Dec before any pair result, and before step 2's
full results were read. DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it.

Inputs: dev rows (scoring.load_dev), features.py, and results/solo_picks.csv from step 2 (each
family's lookback and direction in each group set). Group sets as in step 2: all groups (one
direction for every group), then each group alone.

The written pairs (CLAUDE.md "Pairs"). A conditioner pair is an if-statement: the feature votes
in one half of its conditioner and is silent elsewhere. A voting pair is flipped by its partner.
- P1. 15 x 17: f15 votes as reversal, only where beta (17) is in its top half.
- P2. 18 x 9: f09 votes as momentum where flow (f18) agrees with the move and as reversal where it
  disagrees: x = 0.5 + (x9 - 0.5) x sign(x18 - 0.5).
- P3. 20 x 9: f09 votes as momentum, only where turnover (20) is in its bottom half.
- P4. 2 x 6: f02 votes as momentum, only where group volatility (6) is in its bottom half.
- P5. 1 x 5: f01 votes in its step 2 direction, only where group dispersion (5) is in its bottom half.
- "Fades" (P3, P4) is read as "the momentum is not there", so the feature is silent in the other
  half (DEFAULT; the stronger reading, voting reversal there, would be a separate written pair).
- Lookbacks (DEFAULT): each feature at its step 2 pick in the same group set; f18 takes f09's k;
  f06 takes f02's k, capped at 10 (f06 has no k = 20).

Scoring (DEFAULT):
- A pair's daily P&L counts only the rows where it votes (dates where it never votes drop out).
  "Beats" compares the pooled Sharpe of the daily P&L over the four folds.
- A conditioner pair (P1, P3, P4, P5 and the sweep) joins when (a) its Sharpe beats the feature
  alone (the feature's step 2 pick on all rows), (b) it beats the best fake condition over the
  same number of tries at p < 0.05, and (c) it passes the seven gates on its own rows.
- P2 joins when (a) it beats the plain sum of its two parts (votes of f09 and f18 at the pair's k,
  each in its step 2 direction, added), (b) it beats the best fake partner over the same number of
  tries at p < 0.05, and (c) it passes the seven gates.
- Fakes: the partner slides along time by at least 20 days for the same allocation, wrapping
  round the four folds; turnover (20) is swapped between allocations in the same group instead (a
  random permutation within each group, the same on every date). 100 fakes per partner column.
- Best fake over N tries: one draw takes one fake per partner column (shared by every try that
  uses that column) and keeps the best fake Sharpe over the N tries; 1,000 draws give its
  distribution and p = (1 + draws at or above the real Sharpe) / 1,001. N = 5 for the written
  pairs (their own five tries) and every sweep try in the group set for the sweep.
- Deflated Sharpe against the tries in the same group set and against every try of the kind;
  PBO for the sweep per group set (a date without votes counts as 0).

The sweep: every voting family at its step 2 pick x every conditioner column (f05; f06 and f14 at
k = 3, 5, 10; f17; f20) x top half and bottom half: 20 x 9 x 2 = 360 tries per group set.
"Without" is the feature alone, from step 2.

Only dev rows are read. Usage: python pairs.py [data folder]   (step 2 must have run)
Writes results/pairs_written.csv, pairs_sweep.csv, pairs_folds.csv, pairs_daily.csv and
pairs_report.md (the short summary, also printed).
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import features as ft
import scoring as sc

GROUP_SETS = ("all", 1, 2, 3, 4)
COND_COLS = ("f05", "f06_k3", "f06_k5", "f06_k10", "f14_k3", "f14_k5", "f14_k10", "f17", "f20")
HALVES = ("top", "bottom")
N_FAKES, N_DRAWS, SEED = 100, 1000, 0
WORKERS = 12
WRITTEN = {
    "P1": "15 x 17: an allocation that usually moves with its group but lagged it today catches up tomorrow",
    "P2": "18 x 9: a move backed by flow in the same direction continues; a move against the flow reverts",
    "P3": "20 x 9: momentum holds for slow, low-turnover allocations and fades for fast ones",
    "P4": "2 x 6: group momentum holds in calm stretches and fades in wild ones",
    "P5": "1 x 5: the group's move says more about each allocation when the group moved together",
}


# ---------------------------------------------------------------- the four folds as flat arrays

class Folds:
    """The fold rows as flat arrays, so a partner can slide along time or swap allocations and a
    try can be scored fast. Every array here runs over fold rows only."""

    def __init__(self, dev):
        self.rows = np.flatnonzero(dev.in_folds)                    # dev row of each fold row
        self.y = dev.y[self.rows]
        self.group = dev.group[self.rows]
        dates = np.unique(dev.date[self.rows])                      # positions in dev.dates: time order
        self.p = np.searchsorted(dates, dev.date[self.rows])        # fold date of each row, 0..D-1
        self.D = len(dates)
        self.dates = dates
        _, self.a = np.unique(dev.X["ALLOCATION"].to_numpy()[self.rows], return_inverse=True)
        self.na = self.a.max() + 1
        self.alloc_group = np.zeros(self.na, dtype=int)
        self.alloc_group[self.a] = self.group
        T = dev.dates["time"].to_numpy()[dates]
        W = T.max() - T.min() + 1
        self.slides = []
        for s in range(1, self.D):
            gap = (np.roll(T, -s) - T) % W                          # days from each date to its partner's date
            if np.minimum(gap, W - gap).min() >= sc.EMBARGO_DAYS:
                self.slides.append(s)

    def window(self, group):
        return np.ones(len(self.rows), bool) if group == "all" else self.group == group

    def matrix(self, v):
        V = np.full((self.na, self.D), np.nan)
        V[self.a, self.p] = v
        return V

    def fakes(self, v, swap, seed):
        """N_FAKES fake versions of a partner (values on fold rows): slid along time, or for
        turnover swapped between allocations in the same group."""
        rng = np.random.default_rng(seed)
        V = self.matrix(v)
        if swap:
            out = []
            for _ in range(N_FAKES):
                perm = np.arange(self.na)
                for g in np.unique(self.alloc_group):
                    idx = np.flatnonzero(self.alloc_group == g)
                    perm[idx] = rng.permutation(idx)
                out.append(V[perm[self.a], self.p])
            return out
        slides = rng.choice(self.slides, size=min(N_FAKES, len(self.slides)), replace=False)
        return [V[self.a, (self.p + s) % self.D] for s in slides]

    def sharpe(self, calls, active):
        """Pooled annualised Sharpe of the daily P&L over the active rows."""
        d = self.p[active]
        n = np.bincount(d, minlength=self.D)
        hits = np.bincount(d, weights=(calls[active] == self.y[active]), minlength=self.D)
        keep = n > 0
        if keep.sum() < 2:
            return np.nan
        return sc.stats(2 * (hits[keep] / n[keep] - 0.5))["sharpe"]


def in_half(v, half):
    """A conditioner's top half is above its middle (0.5), its bottom half below; NaN is in neither."""
    with np.errstate(invalid="ignore"):
        return v > 0.5 if half == "top" else v < 0.5


def flipped(x, partner):
    """x flipped by its partner: as it is where the partner is above its middle, mirrored below."""
    with np.errstate(invalid="ignore"):
        return 0.5 + (x - 0.5) * np.sign(partner - 0.5)


# ---------------------------------------------------------------- worker state and tasks

_S = {}


def _init(folder):
    dev = sc.load_dev(folder)
    F, cat = ft.compute(dev.X)
    picks = pd.read_csv(os.path.join(sc.HERE, "results", "solo_picks.csv"), dtype={"group": str})
    _S.update(dev=dev, F=F, cat=cat, picks=picks, fo=Folds(dev))


def pick(family, group):
    p = _S["picks"]
    return p[(p["family"] == family) & (p["group"] == str(group))].iloc[0]


def _dev_mask(fo_mask):
    m = np.zeros(len(_S["dev"].y), bool)
    m[_S["fo"].rows[fo_mask]] = True
    return m


def _score(x, how, fo_active, group, kind, **tag):
    """Everything for one try on its active rows: evaluate's summary, the fold table and the daily
    P&L aligned to the fold dates (NaN where it never votes). how: momentum or reversal."""
    dev, fo = _S["dev"], _S["fo"]
    r = sc.evaluate(dev, x=x, direction=how, mask=_dev_mask(fo_active))
    pnl = np.full(fo.D, np.nan)
    pos = np.searchsorted(fo.dates, dev.dates.set_index("TS").index.get_indexer(r["daily"]["TS"]))
    pnl[pos] = r["daily"]["pnl"].to_numpy()
    s = r["summary"]
    return {"kind": kind, "group": group, **tag, "active_share": fo_active.sum() / fo.window(group).sum(),
            **s}, r["folds"].assign(kind=kind, group=group, **{k: v for k, v in tag.items() if k in ("pair", "feature_col", "cond", "half")}), pnl


def written_task(group):
    """P1-P5 in one group set: the real pairs, their comparisons and N_FAKES fakes each."""
    dev, F, fo = _S["dev"], _S["F"], _S["fo"]
    win = fo.window(group)
    col = lambda name: F[name].to_numpy()
    k9 = int(pick("f09", group)["k"])
    k2 = int(pick("f02", group)["k"])
    specs = {
        "P1": dict(feature_col="f15", direction=sc.REVERSAL, partner="f17", half="top"),
        "P2": dict(feature_col=f"f09_k{k9}", direction=sc.MOMENTUM, partner=f"f18_k{k9}", half=None),
        "P3": dict(feature_col=f"f09_k{k9}", direction=sc.MOMENTUM, partner="f20", half="bottom"),
        "P4": dict(feature_col=f"f02_k{k2}", direction=sc.MOMENTUM, partner=f"f06_k{min(k2, 10)}", half="bottom"),
        "P5": dict(feature_col="f01", direction=pick("f01", group)["direction"], partner="f05", half="bottom"),
    }
    lines, folds, daily, fakes = [], [], {}, {}
    for i, (name, sp) in enumerate(specs.items()):
        x, part = col(sp["feature_col"]), col(sp["partner"])
        xf, pf = x[fo.rows], part[fo.rows]
        tag = {"pair": name, "feature_col": sp["feature_col"], "cond": sp["partner"],
               "half": sp["half"] or "flip", "direction": sp["direction"]}
        if sp["half"] is None:                                      # P2: a voting pair, flipped by its partner
            xp = flipped(x, part)
            line, ft_, pnl = _score(xp, sp["direction"], win, group, "written", **tag)
            parts = [(f"f09_k{k9}", pick("f09", group)["direction"]), (f"f18_k{k9}", pick("f18", group)["direction"])]
            calls = sc.book_calls([sc.vote(col(c), d) for c, d in parts])
            line["compare_with"] = "plain sum: " + " + ".join(f"{c} {d}" for c, d in parts)
            line["compare_sharpe"] = sc.evaluate(dev, calls=calls, mask=_dev_mask(win))["summary"]["sharpe"]
            fake_sh = [fo.sharpe(sc.feature_calls(flipped(xf, fk), sp["direction"]), win)
                       for fk in fo.fakes(pf, swap=False, seed=SEED + 100 + i)]
        else:                                                       # a conditioner pair: silent outside its half
            active = win & in_half(pf, sp["half"])
            line, ft_, pnl = _score(x, sp["direction"], active, group, "written", **tag)
            fam = sp["feature_col"].split("_k")[0]
            alone = pick(fam, group)
            line["compare_with"] = f"alone: {alone['name']} {alone['direction']}"
            line["compare_sharpe"] = alone["sharpe"]
            calls = sc.feature_calls(xf, sp["direction"])
            fake_sh = [fo.sharpe(calls, win & in_half(fk, sp["half"]))
                       for fk in fo.fakes(pf, swap=sp["partner"] == "f20", seed=SEED + 100 + i)]
        line["reason"] = WRITTEN[name]
        lines.append(line)
        folds.append(ft_)
        daily[f"{name}|{group}"] = pnl
        fakes[name] = np.array(fake_sh)
    return group, lines, folds, daily, fakes


def sweep_task(group, cond):
    """Every voting family at its step 2 pick x one conditioner column x both halves, in one group set."""
    F, fo, cat = _S["F"], _S["fo"], _S["cat"]
    win = fo.window(group)
    cv = F[cond].to_numpy()[fo.rows]
    fk_list = fo.fakes(cv, swap=cond == "f20", seed=SEED + COND_COLS.index(cond))
    lines, folds, daily, fakes = [], [], {}, {}
    for family in cat.loc[cat["role"] == "vote", "family"].unique():
        p = pick(family, group)
        x = F[p["name"]].to_numpy()
        calls = sc.feature_calls(x[fo.rows], p["direction"])
        for half in HALVES:
            tag = {"pair": f"{p['name']}|{cond}|{half}", "feature_col": p["name"], "cond": cond, "half": half,
                   "direction": p["direction"]}
            active = win & in_half(cv, half)
            line, ft_, pnl = _score(x, p["direction"], active, group, "sweep", **tag)
            line["compare_with"] = f"alone: {p['name']} {p['direction']}"
            line["compare_sharpe"] = p["sharpe"]
            lines.append(line)
            folds.append(ft_)
            daily[f"{tag['pair']}|{group}"] = pnl
            fakes[tag["pair"]] = np.array([fo.sharpe(calls, win & in_half(fk, half)) for fk in fk_list])
    return group, cond, lines, folds, daily, fakes


# ---------------------------------------------------------------- judging

def best_fake_p(real, fake_matrix, partner_of_try, seed):
    """p of each try against the best fake over all the tries: each draw takes one fake per
    partner column, shared by every try that uses it, and keeps the best fake Sharpe."""
    rng = np.random.default_rng(seed)
    partners = sorted(set(partner_of_try))
    col = np.array([partners.index(c) for c in partner_of_try])
    rows = np.arange(len(real))
    best = np.empty(N_DRAWS)
    for i in range(N_DRAWS):
        pick_ = rng.integers(0, fake_matrix.shape[1], size=len(partners))
        best[i] = np.nanmax(fake_matrix[rows, pick_[col]])
    p = np.array([np.nan if np.isnan(r) else (1 + np.sum(best >= r - 1e-12)) / (1 + N_DRAWS) for r in real])
    return np.where(np.isnan(p), 1.0, p), best


def judge(table, fake_by_pair, daily, seed):
    """Add beats-alone, the fake test, the gates verdict, DSR and (for more than 5 tries) PBO."""
    out = []
    for group, part in table.groupby("group", sort=False):
        part = part.copy()
        fm = np.vstack([fake_by_pair[(group, n)] for n in part["pair"]])
        part["fake_p"], best = best_fake_p(part["sharpe"].to_numpy(), fm, part["cond"].tolist(), seed)
        part["best_fake_sharpe_95"] = np.quantile(best, 0.95)
        part["tries_set"] = len(part)
        keys = [f"{n}|{group}" for n in part["pair"]]
        per_date = [sc.sharpe_per_date(daily[k][~np.isnan(daily[k])]) for k in keys]
        res = [sc.deflated_sharpe(daily[k][~np.isnan(daily[k])], per_date) for k in keys]
        part["dsr_set"] = [r[0] for r in res]
        part["pbo_set"] = sc.pbo(np.column_stack([np.nan_to_num(daily[k]) for k in keys])) if len(keys) > 5 else np.nan
        out.append(part)
    t = pd.concat(out)
    all_sr = [sc.sharpe_per_date(daily[f"{n}|{g}"][~np.isnan(daily[f"{n}|{g}"])]) for n, g in zip(t["pair"], t["group"])]
    t["tries_all"] = len(t)
    t["dsr_all"] = [sc.deflated_sharpe(daily[f"{n}|{g}"][~np.isnan(daily[f"{n}|{g}"])], all_sr)[0]
                    for n, g in zip(t["pair"], t["group"])]
    t["beats_compare"] = t["sharpe"] > t["compare_sharpe"]
    t["beats_fakes"] = t["fake_p"] < sc.ALPHA
    t["all_gates"] = t["gates_passed"] == t["gates_total"]
    t["joins"] = t["beats_compare"] & t["beats_fakes"] & t["all_gates"]
    return t


# ---------------------------------------------------------------- run and report

def run(folder):
    t0 = time.time()
    if not os.path.exists(os.path.join(sc.HERE, "results", "solo_picks.csv")):
        raise SystemExit("results/solo_picks.csv is missing: run solo.py (step 2) first")
    written, sweep, folds, daily, fakes_w, fakes_s = [], [], [], {}, {}, {}
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_init, initargs=(folder,)) as pool:
        jobs = [pool.submit(written_task, g) for g in GROUP_SETS]
        jobs += [pool.submit(sweep_task, g, c) for g in GROUP_SETS for c in COND_COLS]
        for n, job in enumerate(jobs, 1):
            res = job.result()
            if len(res) == 5:
                group, lines, fl, dl, fk = res
                written += lines
                fakes_w.update({(group, k): v for k, v in fk.items()})
            else:
                group, cond, lines, fl, dl, fk = res
                sweep += lines
                fakes_s.update({(group, k): v for k, v in fk.items()})
            folds += fl
            daily.update(dl)
            print(f"  {n}/{len(jobs)} tasks, {time.time() - t0:.0f} s", flush=True)

    written = judge(pd.DataFrame(written), fakes_w, daily, SEED + 1)
    sweep = judge(pd.DataFrame(sweep), fakes_s, daily, SEED + 2)
    out = os.path.join(sc.HERE, "results")
    lead = ["kind", "pair", "group", "feature_col", "direction", "cond", "half", "joins", "beats_compare",
            "beats_fakes", "all_gates", "sharpe", "compare_with", "compare_sharpe", "fake_p",
            "best_fake_sharpe_95", "active_share"]
    written = written[lead + [c for c in written.columns if c not in lead]]
    sweep = sweep[lead + [c for c in sweep.columns if c not in lead]]
    written.to_csv(os.path.join(out, "pairs_written.csv"), index=False)
    sweep.to_csv(os.path.join(out, "pairs_sweep.csv"), index=False)
    keep = set(f"{n}|{g}" for n, g in zip(written["pair"], written["group"]))
    keep |= set(f"{n}|{g}" for n, g, j in zip(sweep["pair"], sweep["group"], sweep["joins"]) if j)
    fl = pd.concat(folds)
    fl = fl[[f"{n}|{g}" in keep for n, g in zip(fl["pair"], fl["group"])]]
    fl.to_csv(os.path.join(out, "pairs_folds.csv"), index=False)
    dev_dates = pd.read_csv(os.path.join(sc.HERE, "qrt_date_order.csv"))
    fd = dev_dates[(dev_dates["block"] == "dev") & (dev_dates["fold"] >= 0)].sort_values(["time", "TS"])
    wide = fd[["TS", "time", "fold"]].reset_index(drop=True)
    wide = pd.concat([wide, pd.DataFrame({k: daily[k] for k in sorted(keep)})], axis=1)
    wide.to_csv(os.path.join(out, "pairs_daily.csv"), index=False)
    text = report(written, sweep, time.time() - t0)
    with open(os.path.join(out, "pairs_report.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def _fmt(v, d=2):
    return "-" if pd.isna(v) else f"{v:.{d}f}"


def report(written, sweep, secs):
    lines = ["# Step 3: pairs", "",
             f"- Written pairs P1-P5 in 5 group sets (25 tries), then the sweep: {len(sweep)} tries "
             f"(20 voting families x 9 conditioner columns x 2 halves x 5 group sets). {secs / 60:.1f} min.",
             "- Joins = beats the feature alone (P2: the plain sum of its parts) on Sharpe, beats the best "
             "fake over the same number of tries (p < 0.05), and passes all 7 gates.", "",
             "## Written pairs", "",
             "| pair | group | feature | Sharpe | compared with | its Sharpe | fake p | gates | DSR | joins |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in written.iterrows():
        lines.append(f"| {r['pair']} | {r['group']} | {r['feature_col']} {r['direction']} ({r['half']} {r['cond']}) | "
                     f"{_fmt(r['sharpe'])} | {r['compare_with']} | {_fmt(r['compare_sharpe'])} | {_fmt(r['fake_p'], 3)} | "
                     f"{int(r['gates_passed'])}/{int(r['gates_total'])} | {_fmt(r['dsr_all'], 3)} | {'yes' if r['joins'] else 'no'} |")
    lines += ["", "## Sweep", ""]
    for group, part in sweep.groupby("group", sort=False):
        lines.append(f"- Group set {group}: {int(part['beats_compare'].sum())} of {len(part)} beat the feature alone, "
                     f"{int(part['beats_fakes'].sum())} beat the best fake, {int(part['joins'].sum())} join. "
                     f"Best fake Sharpe (95th percentile of the best over {len(part)} tries): "
                     f"{_fmt(part['best_fake_sharpe_95'].iloc[0])}. PBO {_fmt(part['pbo_set'].iloc[0])}.")
    top = sweep.sort_values("sharpe", ascending=False).head(15)
    lines += ["", "Top 15 sweep tries by Sharpe:", "",
              "| try | group | Sharpe | alone | fake p | gates | joins |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in top.iterrows():
        lines.append(f"| {r['pair']} {r['direction']} | {r['group']} | {_fmt(r['sharpe'])} | {_fmt(r['compare_sharpe'])} | "
                     f"{_fmt(r['fake_p'], 3)} | {int(r['gates_passed'])}/{int(r['gates_total'])} | {'yes' if r['joins'] else 'no'} |")
    lines.append("\nFiles: results/pairs_written.csv, pairs_sweep.csv, pairs_folds.csv, pairs_daily.csv")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
