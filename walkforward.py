"""The walk-forward (CLAUDE.md rule 3, "Gates inside a picking window", "Versions and the pick rule",
"Walk-forward fixes").

For each fold, the picking window is the 600 days ending 20 days before the fold's first day
(fold 0: time 596-1195, fold 1: 796-1395, fold 2: 996-1595, fold 3: 1196-1795). Steps 2-4 run on
the window only: feature 22 (features.follow_through_blocks), the solo test (solo.py), the written
pairs and the sweep (pairs.py), and the book of each version (book.py). The fold is then scored with
its own window's book (scoring.py on the four folds). No fold day and no later day enters its own
window (checked on every run); the sealed block is never read (scoring.load_dev).

Versions: V1 sign(RET_1) on every row, no picking; V2 the book from shared members only; V3 the full
book (shared and per-group members, the written pairs and the sweep); V4 V3 without the sweep pairs.
Pick rule (CLAUDE.md, unchanged): among V2-V4, keep those whose mean daily P&L beats V1's in at least
3 of the 4 folds; none left -> V1; else the highest pooled t against V1 (its daily P&L minus V1's);
on a tie, the one with fewer members.

The walk-forward fixes (Kiran, 8 Dec, written into CLAUDE.md before this rerun):
1. Inside a window, each 200-day block's rows use 22 measured on the window's other two blocks; the
   fold uses 22 measured on the whole window.
2. Where every book member is silent, the call is sign(RET_1), in the window (P&L, correlations,
   joining) and on the fold, so a book with no members is exactly V1.
3. The whole book must pass the member gates inside its window (60/40 and low beta included); if it
   fails, that window uses V1.

DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it. All were written before the run.
- A group is present in a window block when it has rows on at least half of the block's dates.
  Group 1 starts at time 991, so it has 5 dates in block 0 of fold 1's window: not present there.
- A fold is "beaten" when the version's mean daily P&L over all groups is strictly above V1's.
- Members for the tie-break are summed over the four windows, counting only books the folds used (a
  window that fell back to V1 counts 0); a tie left after that goes to the simpler version: V2, then
  V4, then V3. Pooled t values within 1e-12 count as tied.
- sign(RET_1) calls 1 when RET_1 > 0 and 0 when it is below 0; 0 or missing calls 1 (baselines.py).
- Fix 1: n in 22's pull toward its group counts the allocation's rows in the two measuring blocks;
  the prior weight stays 600.
- Fix 2: a member is silent on a row when its vote is 0 (no reading, or exactly 0.5), as in the 60/40
  gate. Joining is unchanged otherwise: the best candidate starts the book.
- Fix 3: the book gates are the eight gates of scoring.evaluate inside the window: one direction in
  each block, 0 calls right, 1 calls and 0 calls beating their base rates, low beta, the null, the
  halves, and 60/40 over every window row (a book calls every row). A book with no members is V1
  already.
- On the folds, a version is reported with the seven gates; its 60/40 share is shown, not gated.
  Break-it for the picked version removes the strongest member (its first in) of each window book
  the fold used, with silent rows on sign(RET_1), and scores the rest on the folds without
  re-checking their window gates; V1 has nothing to remove.
- Files are named walkforward_fix_*, so the first run's results/walkforward_*.csv and report stay as
  its record.

Usage: python walkforward.py [data folder]    (about 10 minutes on 12 workers)
Writes results/walkforward_fix_*.csv and results/walkforward_fix_report.md (the short summary, also printed).
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

import book as bk
import features as ft
import pairs as pr
import scoring as sc
import solo

WINDOW_DAYS, BLOCKS = 600, 3
PRESENT_SHARE = 0.5            # DEFAULT: present in a block = rows on at least half of its dates
VERSIONS = ("V1", "V2", "V3", "V4")
SIMPLER = {"V1": 0, "V2": 1, "V4": 2, "V3": 3}
GROUP_SETS = ("all", 1, 2, 3, 4)
WORKERS = 12
OUT = os.path.join(sc.HERE, "results")
RUN = "walkforward_fix"        # output file prefix


def _path(name):
    return os.path.join(OUT, f"{RUN}_{name}")


# ---------------------------------------------------------------- windows

def window_bounds(dates, fold, days=WINDOW_DAYS):
    """(lo, hi) in time: the `days` days ending 20 days before the fold's first day."""
    start = int(dates.loc[dates["fold"] == fold, "time"].min())
    hi = start - sc.EMBARGO_DAYS - 1
    return hi - days + 1, hi


def check_window(dev, wdev, fold):
    """No fold day and no later day in the fold's own window; the window is exactly its time range."""
    start = dev.dates.loc[dev.dates["fold"] == fold, "time"].min()
    t = dev.X["time"].to_numpy()
    w = wdev.in_folds
    lo, hi = window_bounds(dev.dates, fold)
    if not (t[w].max() <= start - sc.EMBARGO_DAYS - 1 and (dev.fold[w] < fold).all()):
        raise AssertionError(f"fold {fold}: a fold day or a later day is in its window")
    if not np.array_equal(w, (t >= lo) & (t <= hi)):
        raise AssertionError(f"fold {fold}: the window is not time {lo}-{hi}")


def eligible_groups(wdev, share=PRESENT_SHARE):
    """Groups that may have their own members: present in every block of the window."""
    d = wdev.dates[wdev.dates["fold"] >= 0]
    n_dates = d.groupby("fold").size().reindex(wdev.segments)
    m = wdev.in_folds
    rows = pd.DataFrame({"date": wdev.date[m], "group": wdev.group[m], "block": wdev.fold[m]}).drop_duplicates()
    present = rows.groupby(["group", "block"])["date"].nunique().unstack(fill_value=0)
    present = present.reindex(columns=list(wdev.segments), fill_value=0)
    ok = present.ge(share * n_dates, axis=1).all(axis=1)
    return sorted(int(g) for g in present.index[ok])


def sign_calls(dev):
    """V1: sign(RET_1) momentum on every row."""
    s = np.sign(dev.X["RET_1"].to_numpy(dtype=float))
    return sc.feature_calls(np.where(np.isnan(s), 0.5, (s + 1) / 2), sc.MOMENTUM)


def build_window(dev, cols, fold):
    """The fold's window view, feature 22 (fix 1: each block from the other two blocks, the fold from
    the whole window), the columns with 22 added, and the groups that may have their own members."""
    lo, hi = window_bounds(dev.dates, fold)
    wdev = sc.window(dev, lo, hi, BLOCKS)
    check_window(dev, wdev, fold)
    x22, tables = ft.follow_through_blocks(dev.X, dev.target, wdev.fold)
    wcols = dict(cols)
    wcols["f22"] = x22
    ft_table = pd.concat([t.assign(measured_on="whole window (the fold)" if b == "window" else f"without block {b}")
                          for b, t in tables.items()], ignore_index=True)
    return {"fold": fold, "lo": lo, "hi": hi, "wdev": wdev, "cols": wcols, "ft": ft_table,
            "eligible": eligible_groups(wdev)}


def window_book(wdev, cands, trial_sharpes, fallback, draws=sc.NULL_DRAWS):
    """Fixes 2 and 3 for one window and version: build the book with silent rows on the fallback
    (sign(RET_1)), then judge the whole book by the member gates inside the window, 60/40 included.
    Returns (members built, joining steps, the book's window checks, members the fold uses: the book
    if it passed every gate, else none, which is V1)."""
    members, steps = bk.build(wdev, cands, fallback=fallback)
    chk = bk.checks(wdev, members, cands, trial_sharpes, draws=draws, fallback=fallback, balance_gate=True)
    passed = bool(members) and chk["gates_passed"] == chk["gates_total"]
    return members, steps, chk, (members if passed else [])


# ---------------------------------------------------------------- worker side

_W = {}


def _init(folder):
    dev = sc.load_dev(folder)
    F, cat = ft.compute(dev.X)
    _W.update(dev=dev, cols={c: F[c].to_numpy() for c in F.columns}, cat=cat, win={}, pw={})


def _win(fold):
    if fold not in _W["win"]:
        _W["win"][fold] = build_window(_W["dev"], _W["cols"], fold)
    return _W["win"][fold]


def solo_task(fold, group):
    w = _win(fold)
    lines, daily = solo.solo_tries(w["wdev"], w["cols"], _W["cat"], group)
    return fold, group, lines, daily


def pairs_task(fold, kind, group, cond, picks):
    if fold not in _W["pw"]:
        w = _win(fold)
        families = _W["cat"].loc[_W["cat"]["role"] == "vote", "family"].unique()
        _W["pw"][fold] = pr.Window(w["wdev"], w["cols"], picks, families)
    pw = _W["pw"][fold]
    lines, daily, fakes = pr.written(pw, group) if kind == "written" else pr.sweep(pw, group, cond)
    return fold, kind, group, lines, daily, fakes


# ---------------------------------------------------------------- scoring the folds

def t_against(dev, calls, base, mask=None):
    """Per fold and pooled: mean and t of the daily P&L minus the base's (same dates)."""
    a = sc.daily(dev, calls, mask)
    b = sc.daily(dev, base, mask)
    diff = a["pnl"].to_numpy() - b["pnl"].to_numpy()
    out = {}
    for f in (*sc.FOLDS, "all"):
        m = np.ones(len(a), bool) if f == "all" else a["fold"].to_numpy() == f
        s = sc.stats(diff[m])
        out[f] = (s["mean"], s["t"])
    return out


def score_versions(dev, calls, draws=sc.NULL_DRAWS):
    """One line per version x group set x fold (and pooled), and each version's summary on all groups."""
    lines, summaries = [], {}
    always1 = np.ones(len(dev.y), dtype=np.int8)
    for v, c in {**calls, "always 1": always1}.items():
        for gs in GROUP_SETS:
            mask = None if gs == "all" else dev.group == gs
            r = sc.evaluate(dev, calls=c, mask=mask, draws=draws)
            vs1 = t_against(dev, c, calls["V1"], mask)
            for _, row in r["folds"].iterrows():
                f = row["fold"]
                lines.append({"version": v, "group": gs, "fold": f, "dates": row["dates"], "rows": row["rows"],
                              "accuracy": row["accuracy"], "mean": row["mean"], "sharpe": row["sharpe"], "t": row["t"],
                              "always1_accuracy": row["base_1"], "always1_mean": row["always1_mean"],
                              "excess_mean": row["excess_mean"], "t_vs_always1": row["excess_t"],
                              "mean_vs_v1": vs1[f][0], "t_vs_v1": vs1[f][1], "corr_always1": row["corr_always1"],
                              "share_1": row["share_1"], "acc_1": row["acc_1"], "acc_0": row["acc_0"]})
            if gs == "all":
                summaries[v] = r["summary"]
    return pd.DataFrame(lines), summaries


def pick_rule(scores, members):
    """The pick rule, applied mechanically. scores: score_versions' lines; members: version -> members
    summed over the four windows. Returns (pick, one line per version V2-V4)."""
    s = scores[scores["group"] == "all"].set_index(["version", "fold"])
    rows = []
    for v in ("V2", "V3", "V4"):
        beats = [f for f in sc.FOLDS if s.loc[(v, f), "mean"] > s.loc[("V1", f), "mean"]]
        t = s.loc[(v, "all"), "t_vs_v1"]
        rows.append({"version": v, "folds_beating_v1": len(beats), "which_folds": " ".join(str(f) for f in beats) or "-",
                     **{f"mean_f{f}": s.loc[(v, f), "mean"] for f in sc.FOLDS},
                     **{f"v1_mean_f{f}": s.loc[("V1", f), "mean"] for f in sc.FOLDS},
                     "kept": len(beats) >= 3, "t_vs_v1": t, "members": members[v]})
    table = pd.DataFrame(rows)
    kept = table[table["kept"]].copy()
    if kept.empty:
        pick = "V1"
    else:
        kept["t_key"] = kept["t_vs_v1"].fillna(-np.inf)
        best = kept["t_key"].max()
        top = kept[kept["t_key"] >= best - 1e-12]
        pick = min(top.itertuples(), key=lambda r: (r.members, SIMPLER[r.version])).version
    table["pick"] = table["version"] == pick
    return pick, table


# ---------------------------------------------------------------- the run

def run(folder, workers=WORKERS):
    t0 = time.time()
    dev = sc.load_dev(folder)
    F, cat = ft.compute(dev.X)
    cols = {c: F[c].to_numpy() for c in F.columns}
    wins = {f: build_window(dev, cols, f) for f in sc.FOLDS}
    for f, w in wins.items():
        print(f"fold {f}: window time {w['lo']}-{w['hi']}, {w['wdev'].in_folds.sum():,} rows on "
              f"{(w['wdev'].dates['fold'] >= 0).sum()} dates; groups with their own members: {w['eligible']}", flush=True)

    solo_parts = {f: ([], {}) for f in sc.FOLDS}
    pair_parts = {f: {"written": [], "sweep": [], "daily": {}, "fw": {}, "fs": {}} for f in sc.FOLDS}
    with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(folder,)) as pool:
        jobs = {pool.submit(solo_task, f, g) for f in sc.FOLDS for g in GROUP_SETS}
        left = {f: len(GROUP_SETS) for f in sc.FOLDS}
        done = 0
        while jobs:
            for job in as_completed(list(jobs)):
                jobs.discard(job)
                res = job.result()
                done += 1
                if len(res) == 4:                                   # a solo task
                    f, g, lines, daily = res
                    solo_parts[f][0].extend(lines)
                    solo_parts[f][1].update(daily)
                    left[f] -= 1
                    if left[f] == 0:                                # step 2 of this window is done: start step 3
                        wins[f]["solo"], wins[f]["picks"] = solo.finish(*solo_parts[f])
                        wins[f]["solo_daily"] = solo_parts[f][1]
                        picks = wins[f]["picks"]
                        jobs |= {pool.submit(pairs_task, f, "written", g, None, picks) for g in GROUP_SETS}
                        jobs |= {pool.submit(pairs_task, f, "sweep", g, c, picks) for g in GROUP_SETS for c in pr.COND_COLS}
                        print(f"  fold {f}: step 2 done ({len(wins[f]['solo'])} tries), {time.time() - t0:.0f} s", flush=True)
                else:
                    f, kind, g, lines, daily, fakes = res
                    p = pair_parts[f]
                    p[kind].extend(lines)
                    p["daily"].update(daily)
                    p["fw" if kind == "written" else "fs"].update({(g, k): v for k, v in fakes.items()})
                    if len(p["written"]) + len(p["sweep"]) == 5 * len(GROUP_SETS) + 40 * len(GROUP_SETS) * len(pr.COND_COLS):
                        print(f"  fold {f}: step 3 done, {time.time() - t0:.0f} s", flush=True)
                if done % 40 == 0:
                    print(f"  {done} tasks done, {time.time() - t0:.0f} s", flush=True)
                break                                               # re-read the job set (new jobs may have joined)

    for f in sc.FOLDS:
        p = pair_parts[f]
        wins[f]["written"], wins[f]["sweep"] = pr.finish(p["written"], p["sweep"], p["daily"], p["fw"], p["fs"])

    # step 4: the books (fixes 2 and 3), then the fold calls
    v1 = sign_calls(dev)
    calls = {"V1": v1}
    for v in bk.VERSIONS_BUILT:
        calls[v] = v1.copy()
    books, joining, inwin = [], [], []
    members_of = {f: {} for f in sc.FOLDS}
    for f in sc.FOLDS:
        w = wins[f]
        cands = bk.with_x(bk.candidates(w["picks"], w["written"], w["sweep"], w["eligible"]), w["cols"], dev.group)
        trial_sr = (pd.concat([w["solo"]["sharpe"], w["written"]["sharpe"], w["sweep"]["sharpe"]]).dropna()
                    / np.sqrt(sc.ANNUAL)).tolist()
        fold_rows = dev.fold == f
        for v in bk.VERSIONS_BUILT:
            cv = bk.for_version(cands, v)
            members, steps, chk, used = window_book(w["wdev"], cv, trial_sr, v1)
            members_of[f][v] = used
            calls[v][fold_rows] = bk.book_calls(used, len(dev.y), v1)[fold_rows]
            joining.append(steps.assign(fold=f, version=v))
            failed = [g[5:] for g in chk if g.startswith("gate_") and not chk[g]]
            inwin.append({"fold": f, "version": v, "window": f"{w['lo']}-{w['hi']}", "candidates": len(cv),
                          "members": len(members), "book_passed": bool(used),
                          "fold_uses": "book" if used else "V1",
                          "failed": "; ".join(failed) if members else "no members",
                          **{k: chk[k] for k in ("accuracy", "sharpe", "excess_t", "corr_always1", "share_1", "balance",
                                                 "gates_passed", "gates_total", "half_01_sharpe", "half_23_sharpe",
                                                 "dsr", "dsr_sharpe_to_beat", "pbo")},
                          "tries": len(trial_sr)})
            for i, m in enumerate(members, 1):
                books.append({"fold": f, "version": v, "order": i, "name": m["name"], "kind": m["kind"],
                              "group": m["group"], "feature_col": m["feature_col"], "k": m["k"],
                              "direction": m["direction"], "cond": m["cond"], "half": m["half"],
                              "rank_sharpe": m["rank_sharpe"], "used": bool(used)})
    books = pd.DataFrame(books, columns=["fold", "version", "order", "name", "kind", "group", "feature_col", "k",
                                         "direction", "cond", "half", "rank_sharpe", "used"])
    joining, inwin = pd.concat(joining, ignore_index=True), pd.DataFrame(inwin)
    print(f"  books built, {time.time() - t0:.0f} s", flush=True)

    # score every version on the four folds
    scores, summaries = score_versions(dev, calls)
    n_members = {v: sum(len(members_of[f][v]) for f in sc.FOLDS) for v in bk.VERSIONS_BUILT}
    pick, rule = pick_rule(scores, n_members)
    checks = {"pick": pick, "summary": summaries[pick]}
    if pick != "V1":
        broken = calls[pick].copy()
        for f in sc.FOLDS:
            rest = members_of[f][pick][1:]
            broken[dev.fold == f] = bk.book_calls(rest, len(dev.y), v1)[dev.fold == f]
        checks["removed"] = {f: (members_of[f][pick][0]["name"] if members_of[f][pick] else "- (the fold used V1)")
                             for f in sc.FOLDS}
        checks["broken"] = sc.evaluate(dev, calls=broken)["summary"]
    print(f"  folds scored, {time.time() - t0:.0f} s", flush=True)

    write(dev, wins, calls, scores, summaries, rule, checks, books, joining, inwin)
    text = report(dev, wins, scores, summaries, rule, checks, books, inwin, time.time() - t0)
    with open(_path("report.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)


# ---------------------------------------------------------------- files

def write(dev, wins, calls, scores, summaries, rule, checks, books, joining, inwin):
    os.makedirs(OUT, exist_ok=True)
    scores.to_csv(_path("scores.csv"), index=False)
    gates = []
    for v, s in summaries.items():
        gates.append({"version": v, "what": "the version", **s})
    if "broken" in checks:
        gates.append({"version": checks["pick"], "what": "break-it: without each window's strongest member",
                      "removed": "; ".join(f"fold {f}: {n}" for f, n in checks["removed"].items()), **checks["broken"]})
    pd.DataFrame(gates).to_csv(_path("gates.csv"), index=False)
    rule.to_csv(_path("pick.csv"), index=False)
    books.to_csv(_path("books.csv"), index=False)
    joining.to_csv(_path("joining.csv"), index=False)
    inwin.to_csv(_path("windows.csv"), index=False)
    solo_lines, pair_lines, ft_lines = [], [], []
    for f, w in wins.items():
        solo_lines.append(w["picks"].assign(fold=f, window=f"{w['lo']}-{w['hi']}"))
        keep = ["kind", "pair", "group", "feature_col", "direction", "cond", "half", "joins", "joins_book",
                "idea_joins", "beats_compare", "beats_fakes", "all_gates", "sharpe", "compare_with", "compare_sharpe",
                "fake_p", "best_fake_sharpe_95", "active_share", "accuracy", "excess_t", "corr_always1", "balance",
                "null_p", "half_01_sharpe", "half_23_sharpe", "gates_passed", "gates_total", "dsr_set", "dsr_all",
                "pbo_set", "block0_mean", "block1_mean", "block2_mean"]
        for t in (w["written"], w["sweep"]):
            pair_lines.append(t[keep].assign(fold=f))
        ft_lines.append(w["ft"].assign(fold=f, window=f"{w['lo']}-{w['hi']}"))
    pd.concat(solo_lines, ignore_index=True).to_csv(_path("solo.csv"), index=False)
    pd.concat(pair_lines, ignore_index=True).to_csv(_path("pairs.csv"), index=False)
    pd.concat(ft_lines, ignore_index=True).to_csv(_path("follow_through.csv"), index=False)
    d = sc.daily(dev, calls["V1"])[["TS", "time", "fold", "always1"]].rename(columns={"always1": "always_1"})
    for v, c in calls.items():
        d[v] = sc.daily(dev, c)["pnl"].to_numpy()
    d.to_csv(_path("daily.csv"), index=False)


# ---------------------------------------------------------------- report

def _f(v, d=2):
    return "-" if v is None or pd.isna(v) else f"{v:.{d}f}"


def _member_key(r):
    """A member's identity across windows (lookback left out): kind, idea, condition, group set.
    No '|' in it: it goes into markdown tables."""
    fam = r["feature_col"].split("_k")[0]
    where = "all groups" if str(r["group"]) == "all" else f"group {r['group']}"
    if r["kind"] == "written":
        return f"{r['name'].split('|')[0]}: {fam} x {r['cond'].split('_k')[0]} ({where})"
    if r["kind"] == "sweep":
        return f"{fam} if {r['cond']} in its {r['half']} half ({where})"
    return f"{fam} ({where})"


def _uses(inwin, f, v):
    """How a version's fold was called: the window's book (its member count), or V1 and why."""
    r = inwin[(inwin["fold"] == f) & (inwin["version"] == v)].iloc[0]
    if r["book_passed"]:
        return f"book ({int(r['members'])})"
    return "V1 (no members)" if r["members"] == 0 else f"V1 (failed: {r['failed']})"


def summary(s, rule, checks, books, inwin):
    """The first bullets of the report: the pick and the headline numbers, out of sample."""
    pick = checks["pick"]
    n_days = int(s.loc[("V1", "all", "all"), "dates"])
    r = rule.set_index("version")
    out = ["## Summary", "",
           f"- **Pick: {pick}** (the pick rule, applied mechanically). " + (
               "No book beat sign(RET_1) in 3 of the 4 folds." if pick == "V1" else
               f"It beat sign(RET_1) in {int(r.loc[pick, 'folds_beating_v1'])} of 4 folds, with the highest pooled t "
               f"against it ({_f(r.loc[pick, 't_vs_v1'])}) among the books that did.")]
    acc = "; ".join(f"{v} {_f(s.loc[(v, 'all', 'all'), 'accuracy'] * 100)}%" for v in (*VERSIONS, "always 1"))
    out.append(f"- Accuracy over the {n_days} fold days, all groups: {acc}.")
    out.append("- Folds where a book's mean daily P&L beat sign(RET_1)'s: "
               + "; ".join(f"{v} {int(r.loc[v, 'folds_beating_v1'])} of 4" for v in ("V2", "V3", "V4"))
               + ". Pooled t against sign(RET_1): "
               + "; ".join(f"{v} " + ("same calls as V1" if pd.isna(r.loc[v, "t_vs_v1"])
                                       and s.loc[(v, "all", "all"), "mean_vs_v1"] == 0 else _f(r.loc[v, "t_vs_v1"]))
                           for v in ("V2", "V3", "V4")) + ".")
    out.append("- Share of 1 calls on the fold days: "
               + "; ".join(f"{v} {_f(s.loc[(v, 'all', 'all'), 'share_1'] * 100, 1)}%" for v in VERSIONS)
               + ". Correlation with always 1 (daily P&L): "
               + "; ".join(f"{v} {_f(s.loc[(v, 'all', 'all'), 'corr_always1'])}" for v in VERSIONS) + ".")
    used = {v: int(inwin[(inwin["version"] == v)]["book_passed"].sum()) for v in ("V2", "V3", "V4")}
    out.append("- Folds that used their window's book (the rest used V1: no members, or the book failed its "
               "window gates): " + "; ".join(f"{v} {n} of 4" for v, n in used.items()) + ".")
    sm = checks["summary"]
    line = (f"- {pick} on the fold days: halves {'pass' if sm['gate_halves'] else 'fail'} "
            f"(Sharpe {_f(sm['half_01_sharpe'])} in folds 0-1, {_f(sm['half_23_sharpe'])} in folds 2-3); "
            f"gates {int(sm['gates_passed'])}/{int(sm['gates_total'])}")
    if "broken" in checks:
        b = checks["broken"]
        line += (f"; break-it {'pass' if b['gates_passed'] == b['gates_total'] else 'fail'} "
                 f"(gates {int(b['gates_passed'])}/{int(b['gates_total'])} without each window's strongest member)")
    out.append(line + ".")
    bv = books[(books["version"] == "V3") & books["used"]]
    if not bv.empty:
        n_win = bv.assign(key=bv.apply(_member_key, axis=1)).groupby("key")["fold"].nunique()
        out.append(f"- V3's members used in all 4 folds: {', '.join(n_win[n_win == 4].index) or 'none'}; "
                   f"{int((n_win < 4).sum())} others came and went.")
    return out + [""]


def report(dev, wins, scores, summaries, rule, checks, books, inwin, secs):
    s = scores.set_index(["version", "group", "fold"])
    vs = list(VERSIONS) + ["always 1"]
    folds = (*sc.FOLDS, "all")
    pick = checks["pick"]
    L = ["# Walk-forward with the 8 Dec fixes: picked on 600-day windows, scored on the folds", "",
         "Rule 3: each fold is picked on the 600 days ending 20 days before it, then scored. Same versions and "
         "pick rule as the first run. Sealed block closed. Nothing frozen.", ""]
    L += summary(s, rule, checks, books, inwin)
    L += ["## What changed since the first run (fixes written into CLAUDE.md before this run)", "",
          "1. Follow-through (22) inside a window: each 200-day block uses 22 measured on the other two blocks. "
          "The fold uses 22 measured on the whole window.",
          "2. Rows where every book member is silent call sign(RET_1), not 1, in the window and on the fold. "
          "A book with no members is exactly V1.",
          "3. The whole book must pass the member gates inside its window (60/40 and low beta included), "
          "or the fold uses V1.", ""]
    L += ["## What ran", "",
          f"- {len(sc.FOLDS)} windows. Each: 570 solo tries, 25 written-pair tries, 2,000 sweep tries, then the "
          f"books V2-V4. V1 is sign(RET_1), no picking. {secs / 60:.1f} min.",
          f"- Scored on the {int(s.loc[('V1', 'all', 'all'), 'dates'])} fold days "
          f"({int(s.loc[('V1', 'all', 'all'), 'rows']):,} rows). Every number below is out of sample unless it says "
          f"\"in the window\".", ""]
    L += ["## The windows", "",
          "| fold | window (time) | dates | groups with their own members | solo passes (all/1/2/3/4) | pairs passing (written + sweep) | fold called by: V2 / V3 / V4 |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for f, w in wins.items():
        pk = w["picks"]
        sp = "/".join(str(int(pk[(pk["group"].astype(str) == str(g)) & pk["joins_book"]].shape[0])) for g in GROUP_SETS)
        pj = f"{int(w['written']['joins_book'].sum())} + {int(w['sweep']['joins_book'].sum())}"
        nm = " / ".join(_uses(inwin, f, v) for v in bk.VERSIONS_BUILT)
        L.append(f"| {f} | {w['lo']}-{w['hi']} | {(w['wdev'].dates['fold'] >= 0).sum()} | "
                 f"{', '.join(map(str, w['eligible'])) or 'none'} | {sp} | {pj} | {nm} |")
    L += ["", "- Solo passes count families that may join the book (a preset idea counts once, as its z-score).",
          "- \"book (n)\": the fold used the window's book of n members. \"V1 (...)\": it used sign(RET_1), because the "
          "book had no members or failed the gates named.", ""]

    def wide(metric, digits, title, group="all", scale=1.0):
        out = [f"**{title}**", "", "| version | fold 0 | fold 1 | fold 2 | fold 3 | pooled |", "| --- | --- | --- | --- | --- | --- |"]
        for v in vs:
            if metric.endswith("v1") and v == "V1":
                continue
            out.append(f"| {v} | " + " | ".join(_f(s.loc[(v, group, f), metric] * scale, digits) for f in folds) + " |")
        return out + [""]

    L += ["## Out of sample, all groups", ""]
    L += wide("accuracy", 2, "Accuracy %", scale=100)
    L += wide("sharpe", 2, "Sharpe (annualised)")
    L += wide("t_vs_always1", 2, "t against always 1")
    L += wide("t_vs_v1", 2, "t against V1, sign(RET_1)")
    L += ["- A dash in a t column: the same calls as the yardstick on every day there, so nothing to test.", ""]
    L += wide("share_1", 1, "Share of 1 calls %", scale=100)
    L += wide("corr_always1", 2, "Correlation with always 1 (daily P&L)")
    L += ["- The low-beta gate wants this correlation under 0.4; the 60/40 rule wants 1 calls between 40% and 60%.", ""]
    L += ["## Out of sample, by group", ""]
    for g in (1, 2, 3, 4):
        L += [f"**Group {g}**", "",
              "| version | acc f0 | acc f1 | acc f2 | acc f3 | acc pooled | Sharpe | t vs always 1 | t vs V1 | 1 calls % | corr always 1 |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for v in vs:
            r = s.loc[(v, g, "all")]
            L.append(f"| {v} | " + " | ".join(_f(s.loc[(v, g, f), "accuracy"] * 100) for f in sc.FOLDS)
                     + f" | {_f(r['accuracy'] * 100)} | {_f(r['sharpe'])} | {_f(r['t_vs_always1'])} | "
                     + ("-" if v == "V1" else _f(r["t_vs_v1"]))
                     + f" | {_f(r['share_1'] * 100, 1)} | {_f(r['corr_always1'])} |")
        L.append("")

    L += ["## The pick rule, applied mechanically", "",
          "| version | folds where its mean daily P&L beats V1's | count | kept (3+) | pooled t vs V1 | members (4 windows) |",
          "| --- | --- | --- | --- | --- | --- |"]
    for _, r in rule.iterrows():
        L.append(f"| {r['version']} | {r['which_folds']} | {r['folds_beating_v1']} | {'yes' if r['kept'] else 'no'} | "
                 f"{_f(r['t_vs_v1'])} | {r['members']} |")
    kept = rule[rule["kept"]]
    L += ["", "- Members count only the books the folds used.",
          f"- **Pick: {pick}.** " + (
              "No version beat V1 in 3 of the 4 folds, so the rule falls back to V1." if pick == "V1" else
              f"Kept: {', '.join(kept['version'])}; {pick} has the highest pooled t against V1."), ""]

    sm = summaries[pick]
    gate_names = [c for c in sm if c.startswith("gate_")]
    n_days = int(s.loc[("V1", "all", "all"), "dates"])
    L += [f"## {pick} on the out-of-sample days: halves and break-it", "",
          f"- Halves (folds 0-1 against folds 2-3): Sharpe {_f(sm['half_01_sharpe'])} and {_f(sm['half_23_sharpe'])}: "
          f"{'pass' if sm['gate_halves'] else 'fail'}.",
          f"- Gates on the {n_days} days: {int(sm['gates_passed'])}/{int(sm['gates_total'])}"
          + (f" (failed: {', '.join(g[5:] for g in gate_names if not sm[g])})" if sm['gates_passed'] < sm['gates_total'] else "")
          + f". 1 calls: {_f(sm['share_1'] * 100, 1)}% of rows; correlation with always 1: {_f(sm['corr_always1'])}."]
    if "broken" in checks:
        b = checks["broken"]
        L += [f"- Break-it, without each window's strongest member ("
              + "; ".join(f"fold {f}: {n}" for f, n in checks["removed"].items()) + "): "
              f"accuracy {_f(b['accuracy'] * 100)}%, Sharpe {_f(b['sharpe'])}, t vs always 1 {_f(b['excess_t'])}, "
              f"gates {int(b['gates_passed'])}/{int(b['gates_total'])}"
              + (f" (failed: {', '.join(g[5:] for g in gate_names if not b[g])})" if b['gates_passed'] < b['gates_total'] else "")
              + "."]
    else:
        L += ["- Break-it: V1 is one rule (sign(RET_1)), so there is no member to remove."]
    L.append("")

    L += ["## Each window's book", ""]
    for v in bk.VERSIONS_BUILT:
        bv = books[books["version"] == v]
        L += [f"**{v}**" + (" (the pick)" if v == pick else ""), ""]
        L += ["| member | fold 0 | fold 1 | fold 2 | fold 3 |", "| --- | --- | --- | --- | --- |",
              "| **the fold used** | " + " | ".join(_uses(inwin, f, v) for f in sc.FOLDS) + " |"]
        if bv.empty:
            L += ["", "- No members in any window: every fold used V1.", ""]
            continue
        bv = bv.assign(key=bv.apply(_member_key, axis=1))
        keys = bv.groupby("key")["fold"].nunique().sort_values(ascending=False).index
        for key in keys:
            cells = []
            for f in sc.FOLDS:
                r = bv[(bv["key"] == key) & (bv["fold"] == f)]
                cells.append("" if r.empty else "; ".join(
                    f"{x['direction'][:3]}" + ("" if pd.isna(x["k"]) else f" k{int(x['k'])}") + f" (#{x['order']})"
                    for _, x in r.iterrows()))
            L.append(f"| {key} | " + " | ".join(cells) + " |")
        n_win = bv.groupby("key")["fold"].nunique()
        L += ["", f"- Picked in all 4 windows: {', '.join(n_win[n_win == 4].index) or 'none'}.",
              f"- Picked in 1-3 windows: {', '.join(n_win[n_win < 4].index) or 'none'}.", ""]
    L += ["- Cells: direction (mom/rev), lookback, and the order it joined (#1 = first in = strongest). A window's "
          "members are listed even when its book failed the gates and the fold used V1.", ""]

    L += ["## Inside the windows (in sample, for the record)", "",
          "| fold | version | candidates | members | Sharpe in the window | 1 calls % | corr always 1 | book gates | failed | fold uses | DSR | PBO |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in inwin.iterrows():
        L.append(f"| {r['fold']} | {r['version']} | {r['candidates']} | {r['members']} | {_f(r['sharpe'])} | "
                 f"{_f(r['share_1'] * 100, 1)} | {_f(r['corr_always1'])} | "
                 f"{int(r['gates_passed'])}/{int(r['gates_total'])} | {r['failed'] or '-'} | {r['fold_uses']} | "
                 f"{_f(r['dsr'], 3)} | {_f(r['pbo'])} |")
    L += ["", "- The book gates are the member gates inside the window (fix 3); the book calls every row, with "
          "sign(RET_1) where all members are silent (fix 2).",
          "- DSR is against every try of steps 2-3 in that window; PBO over that version's candidates.",
          "- Follow-through (22) inside a window is measured on the other two blocks (fix 1), so a pair using it is "
          "not judged on the targets that measured it.", ""]
    L += ["## Choices made before the run (DEFAULT in the code)", "",
          "- 60/40: a row counts as voted on when its vote is not 0 (no reading, or exactly 0.5, is left out).",
          "- A group is present in a window block when it has rows on at least half of the block's dates "
          "(group 1 has 5 dates in block 0 of fold 1's window: not present).",
          "- The all-presets gate also applies to sweep pairs of features 4 and 13 (all three presets' pairs "
          "must join, in one direction; only the z-score pair joins the book).",
          "- Follow-through: Pearson correlation; fewer than 3 rows -> the group's value; its fakes swap it between "
          "allocations in the same group. Fix 1: n counts the rows in the two measuring blocks; the 600 stays.",
          "- A flip pair (P2, P5) counts only rows where it has a reading.",
          "- Fix 2: a member is silent on a row when its vote is 0 (no reading, or exactly 0.5). The best candidate "
          "still starts the book.",
          "- Fix 3: the book gates are the eight member gates inside the window, with 60/40 over every row. A window "
          "that used V1 counts 0 members in the pick rule's tie-break.",
          "- Break-it removes the first member of each book a fold used; the rest keeps sign(RET_1) on silent rows and "
          "is not re-checked in its window.",
          "- Ties in the pick rule after members: the simpler version (V2, then V4, then V3).", "",
          f"Files: results/{RUN}_scores.csv, {RUN}_pick.csv, {RUN}_gates.csv, {RUN}_books.csv, {RUN}_joining.csv, "
          f"{RUN}_windows.csv, {RUN}_solo.csv, {RUN}_pairs.csv, {RUN}_follow_through.csv, {RUN}_daily.csv. "
          "The first run's files (results/walkforward_*.csv, walkforward_report.md) are unchanged."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
