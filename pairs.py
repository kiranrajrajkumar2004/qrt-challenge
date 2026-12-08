"""Step 3: the written pairs P1-P5, then the sweep of every voting feature with and without every
conditioner, inside one picking window (rule 3). walkforward.py runs it for each fold's window,
after step 2 (solo.py) on the same window. DEFAULT marks a choice CLAUDE.md leaves open.

Inputs: a window view of dev (scoring.window), the feature columns with feature 22 measured on that
window (features.follow_through), and step 2's picks on the same window (each family's lookback and
direction in each group set). Group sets: all groups (one direction for every group), then each
group alone. Everything below is computed on the window's rows and dates only.

The written pairs (CLAUDE.md "Pairs"). A conditioner pair is an if-statement: the feature votes
in one half of its conditioner and is silent elsewhere. A flip pair is flipped by its partner.
- P1. 15 x 17: f15 votes as reversal, only where beta (17) is in its top half.
- P2. 18 x 9: f09 votes as momentum where flow (f18) agrees with the move and as reversal where it
  disagrees: x = 0.5 + (x9 - 0.5) x sign(x18 - 0.5).
- P3. 20 x 9: f09 votes as momentum, only where turnover (20) is in its bottom half.
- P4. 2 x 6: f02 votes as momentum, only where group volatility (6) is in its bottom half.
- P5. 9 x 22 (8 Dec; it was 1 x 5): f09 votes as momentum where follow-through (22) is in its top
  half and as reversal in its bottom half: x = 0.5 + (x9 - 0.5) x sign(x22 - 0.5).
- "Fades" (P3, P4) is read as "the momentum is not there", so the feature is silent in the other
  half (DEFAULT; the stronger reading, voting reversal there, would be a separate written pair).
- Lookbacks (DEFAULT): each feature at its step 2 pick in the same group set; f18 takes f09's k;
  f06 takes f02's k, capped at 10 (f06 has no k = 20).

Scoring (DEFAULT):
- A pair's daily P&L counts only the rows where it votes (dates where it never votes drop out): a
  conditioner pair's half, a flip pair's rows with a reading. "Beats" compares the pooled Sharpe of
  the daily P&L over the window.
- A conditioner pair (P1, P3, P4, P5 and the sweep) joins when (a) its Sharpe beats the feature
  alone (the feature's step 2 pick on all rows), (b) it beats the best fake condition over the
  same number of tries at p < 0.05, and (c) it passes the eight gates (60/40 included) on its rows.
- P2 joins when (a) it beats the plain sum of its two parts (votes of f09 and f18 at the pair's k,
  each in its step 2 direction, added), (b) it beats the best fake partner over the same number of
  tries at p < 0.05, and (c) it passes the eight gates.
- Fakes: the partner slides along time by at least 20 days for the same allocation, wrapping
  round the window; turnover (20) and follow-through (22) are swapped between allocations in the
  same group instead (a random permutation within each group, the same on every date). 100 fakes
  per partner column.
- Best fake over N tries: one draw takes one fake per partner column (shared by every try that
  uses that column) and keeps the best fake Sharpe over the N tries; 1,000 draws give its
  distribution and p = (1 + draws at or above the real Sharpe) / 1,001. N = 5 for the written
  pairs (their own five tries) and every sweep try in the group set for the sweep.
- All presets must pass (8 Dec): a sweep pair of feature 4 or 13 (one conditioner, one half, one
  group set) passes only if the pairs of all three presets join, in one direction; then only the
  z-score pair may join the book (joins_book).
- Deflated Sharpe against the tries in the same group set and against every try of the kind;
  PBO for the sweep per group set (a date without votes counts as 0).

The sweep: every voting family at its step 2 pick x every conditioner column (f05; f06 and f14 at
k = 3, 5, 10; f17; f20; f22) x top half and bottom half: 20 x 10 x 2 = 400 tries per group set.
"Without" is the feature alone, from step 2.

Library only: python walkforward.py runs it.
"""
import numpy as np
import pandas as pd

import scoring as sc
import solo

GROUP_SETS = ("all", 1, 2, 3, 4)
COND_COLS = ("f05", "f06_k3", "f06_k5", "f06_k10", "f14_k3", "f14_k5", "f14_k10", "f17", "f20", "f22")
SWAPPED = ("f20", "f22")          # partners that barely change, or not at all: swapped, not slid
HALVES = ("top", "bottom")
N_FAKES, N_DRAWS, SEED = 100, 1000, 0
WRITTEN = {
    "P1": "15 x 17: an allocation that usually moves with its group but lagged it today catches up tomorrow",
    "P2": "18 x 9: a move backed by flow in the same direction continues; a move against the flow reverts",
    "P3": "20 x 9: momentum holds for slow, low-turnover allocations and fades for fast ones",
    "P4": "2 x 6: group momentum holds in calm stretches and fades in wild ones",
    "P5": "9 x 22: momentum for trend-like allocations (top half of 22), reversal for reverting ones",
}


# ---------------------------------------------------------------- the scored rows as flat arrays

class Folds:
    """The scored rows of a Dev view (a picking window, or the four folds) as flat arrays, so a
    partner can slide along time or swap allocations and a try can be scored fast."""

    def __init__(self, dev):
        self.rows = np.flatnonzero(dev.in_folds)                    # dev row of each scored row
        self.y = dev.y[self.rows]
        self.group = dev.group[self.rows]
        dates = np.unique(dev.date[self.rows])                      # positions in dev.dates: time order
        self.p = np.searchsorted(dates, dev.date[self.rows])        # scored date of each row, 0..D-1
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
        """N_FAKES fake versions of a partner (values on scored rows): slid along time, or swapped
        between allocations in the same group."""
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


# ---------------------------------------------------------------- one picking window

class Window:
    """What the pair tasks need for one picking window: its Dev view, the feature columns (name ->
    values on every dev row, feature 22 measured on this window), step 2's picks on it, and its
    scored rows as flat arrays."""

    def __init__(self, wdev, cols, picks, families):
        self.dev, self.cols, self.picks, self.families = wdev, cols, picks, list(families)
        self.fo = Folds(wdev)
        self.date_pos = pd.Index(wdev.dates["TS"])

    def pick(self, family, group):
        p = self.picks
        return p[(p["family"] == family) & (p["group"].astype(str) == str(group))].iloc[0]

    def dev_mask(self, fo_mask):
        m = np.zeros(len(self.dev.y), bool)
        m[self.fo.rows[fo_mask]] = True
        return m

    def score(self, x, how, fo_active, group, kind, **tag):
        """Everything for one try on its active rows: evaluate's summary (eight gates) and the daily
        P&L aligned to the window's dates (NaN where it never votes)."""
        r = sc.evaluate(self.dev, x=x, direction=how, mask=self.dev_mask(fo_active), balance_gate=True)
        pnl = np.full(self.fo.D, np.nan)
        pos = np.searchsorted(self.fo.dates, self.date_pos.get_indexer(r["daily"]["TS"]))
        pnl[pos] = r["daily"]["pnl"].to_numpy()
        line = {"kind": kind, "group": group, **tag,
                "active_share": fo_active.sum() / max(self.fo.window(group).sum(), 1), **r["summary"],
                **{f"block{b}_mean": m for b, m in zip(self.dev.segments, r["folds"]["mean"])}}
        return line, pnl


def written(w, group):
    """P1-P5 in one group set: the real pairs, their comparisons and N_FAKES fakes each."""
    fo = w.fo
    win = fo.window(group)
    k9 = int(w.pick("f09", group)["k"])
    k2 = int(w.pick("f02", group)["k"])
    specs = {
        "P1": dict(feature_col="f15", direction=sc.REVERSAL, partner="f17", half="top"),
        "P2": dict(feature_col=f"f09_k{k9}", direction=sc.MOMENTUM, partner=f"f18_k{k9}", half="flip"),
        "P3": dict(feature_col=f"f09_k{k9}", direction=sc.MOMENTUM, partner="f20", half="bottom"),
        "P4": dict(feature_col=f"f02_k{k2}", direction=sc.MOMENTUM, partner=f"f06_k{min(k2, 10)}", half="bottom"),
        "P5": dict(feature_col=f"f09_k{k9}", direction=sc.MOMENTUM, partner="f22", half="flip"),
    }
    lines, daily, fakes = [], {}, {}
    for i, (name, sp) in enumerate(specs.items()):
        x, part = w.cols[sp["feature_col"]], w.cols[sp["partner"]]
        xf, pf = x[fo.rows], part[fo.rows]
        tag = {"pair": name, "feature_col": sp["feature_col"], "cond": sp["partner"], "half": sp["half"],
               "direction": sp["direction"]}
        fk_list = fo.fakes(pf, swap=sp["partner"] in SWAPPED, seed=SEED + 100 + i)
        if sp["half"] == "flip":                                    # flipped by its partner, silent without a reading
            xp = flipped(x, part)
            line, pnl = w.score(xp, sp["direction"], win & ~np.isnan(xp[fo.rows]), group, "written", **tag)
            fake_sh = []
            for fk in fk_list:
                xk = flipped(xf, fk)
                fake_sh.append(fo.sharpe(sc.feature_calls(xk, sp["direction"]), win & ~np.isnan(xk)))
        else:                                                       # a conditioner pair: silent outside its half
            line, pnl = w.score(x, sp["direction"], win & in_half(pf, sp["half"]), group, "written", **tag)
            calls = sc.feature_calls(xf, sp["direction"])
            fake_sh = [fo.sharpe(calls, win & in_half(fk, sp["half"])) for fk in fk_list]
        if name == "P2":                                            # two voting features: against their plain sum
            parts = [(f"f09_k{k9}", w.pick("f09", group)["direction"]), (f"f18_k{k9}", w.pick("f18", group)["direction"])]
            calls = sc.book_calls([sc.vote(w.cols[c][fo.rows], d) for c, d in parts])
            line["compare_with"] = "plain sum: " + " + ".join(f"{c} {d}" for c, d in parts)
            line["compare_sharpe"] = fo.sharpe(calls, win)
        else:                                                       # a conditioner: against the feature alone
            alone = w.pick(sp["feature_col"].split("_k")[0], group)
            line["compare_with"] = f"alone: {alone['name']} {alone['direction']}"
            line["compare_sharpe"] = alone["sharpe"]
        line["reason"] = WRITTEN[name]
        lines.append(line)
        daily[f"{name}|{group}"] = pnl
        fakes[name] = np.array(fake_sh)
    return lines, daily, fakes


def sweep(w, group, cond):
    """Every voting family at its step 2 pick x one conditioner column x both halves, in one group set."""
    fo = w.fo
    win = fo.window(group)
    cv = w.cols[cond][fo.rows]
    fk_list = fo.fakes(cv, swap=cond in SWAPPED, seed=SEED + COND_COLS.index(cond))
    lines, daily, fakes = [], {}, {}
    for family in w.families:
        p = w.pick(family, group)
        x = w.cols[p["name"]]
        calls = sc.feature_calls(x[fo.rows], p["direction"])
        for half in HALVES:
            tag = {"pair": f"{p['name']}|{cond}|{half}", "feature_col": p["name"], "cond": cond, "half": half,
                   "direction": p["direction"]}
            line, pnl = w.score(x, p["direction"], win & in_half(cv, half), group, "sweep", **tag)
            line["compare_with"] = f"alone: {p['name']} {p['direction']}"
            line["compare_sharpe"] = p["sharpe"]
            lines.append(line)
            daily[f"{tag['pair']}|{group}"] = pnl
            fakes[tag["pair"]] = np.array([fo.sharpe(calls, win & in_half(fk, half)) for fk in fk_list])
    return lines, daily, fakes


# ---------------------------------------------------------------- judging

def best_fake_p(real, fake_matrix, partner_of_try, seed, lengths=None):
    """p of each try against the best fake over all the tries: each draw takes one fake per
    partner column, shared by every try that uses it, and keeps the best fake Sharpe.
    lengths: fakes per try when partners have different numbers of fakes (rows padded with NaN);
    a short window can have fewer than N_FAKES slides."""
    rng = np.random.default_rng(seed)
    partners = sorted(set(partner_of_try))
    col = np.array([partners.index(c) for c in partner_of_try])
    rows = np.arange(len(real))
    n_of = None
    if lengths is not None and len(set(lengths)) > 1:
        n_of = np.array([lengths[list(partner_of_try).index(c)] for c in partners])
    best = np.empty(N_DRAWS)
    for i in range(N_DRAWS):
        if n_of is None:
            pick_ = rng.integers(0, fake_matrix.shape[1], size=len(partners))
        else:
            pick_ = rng.integers(0, n_of)
        best[i] = np.nanmax(fake_matrix[rows, pick_[col]])
    p = np.array([np.nan if np.isnan(r) else (1 + np.sum(best >= r - 1e-12)) / (1 + N_DRAWS) for r in real])
    return np.where(np.isnan(p), 1.0, p), best


def judge(table, fake_by_pair, daily, seed):
    """Add beats-alone, the fake test, the gates verdict, DSR, (for more than 5 tries) PBO, and the
    all-presets gate (joins_book)."""
    out = []
    for group, part in table.groupby("group", sort=False):
        part = part.copy()
        fk = [fake_by_pair[(group, n)] for n in part["pair"]]
        lengths = [len(f) for f in fk]
        fm = np.full((len(fk), max(lengths)), np.nan)
        for i, f in enumerate(fk):
            fm[i, :len(f)] = f
        part["fake_p"], best = best_fake_p(part["sharpe"].to_numpy(), fm, part["cond"].tolist(), seed, lengths)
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
    return presets_rule(t)


def presets_rule(t):
    """The all-presets gate for pairs: the pair of a preset idea (one conditioner, half and group set)
    passes only if the pairs of all three presets join, in one direction; then only the z-score
    pair may join the book. Other pairs join the book when they join."""
    t = t.copy()
    fam = t["feature_col"].str.split("_k").str[0]
    pre = fam.isin(solo.IDEA_OF)
    t["idea"] = fam.map(solo.IDEA_OF).fillna(fam)
    t["idea_joins"] = t["joins"].astype(bool)
    for _, part in t[pre].groupby(["group", "idea", "cond", "half"], sort=False):
        ok = (len(part) == 3 and set(fam[part.index]) == set(solo.PRESET_IDEAS[part["idea"].iloc[0]])
              and bool(part["joins"].all()) and part["direction"].nunique() == 1)
        t.loc[part.index, "idea_joins"] = ok
    t["joins_book"] = np.where(pre, fam.isin(solo.Z_FAMILY.values()) & t["idea_joins"], t["joins"]).astype(bool)
    return t


def finish(written_lines, sweep_lines, daily, fakes_w, fakes_s):
    """All pair tries of one window -> (written table, sweep table), judged."""
    return (judge(pd.DataFrame(written_lines), fakes_w, daily, SEED + 1),
            judge(pd.DataFrame(sweep_lines), fakes_s, daily, SEED + 2))


if __name__ == "__main__":
    raise SystemExit("pairs.py is a library now: run python walkforward.py (rule 3: pick on a window, never on the folds)")
