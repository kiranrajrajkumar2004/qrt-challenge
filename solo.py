"""Step 2 of the plan: the solo test of every voting feature x lookback x direction, shared and per group.

Every voting column of features.py (57: 20 families with their lookbacks) is scored both ways,
momentum and reversal, on the four folds: on all groups together ("all", one direction for every
group) and on each group alone. 57 x 2 x 5 = 570 tries. Each try gets everything in
scoring.evaluate: the fold table, buckets, the right null, halves and the seven gates.

Picks, per family (a feature variant over its lookbacks) and group set. DEFAULT marks a choice
CLAUDE.md leaves open; Kiran can change it.
- Lookback on the floor: scoring.floor_pick on the pooled Sharpe across neighbouring lookbacks.
- Direction: the one with the higher floor (DEFAULT).
- A family passes when its pick passes all seven gates.
- Deflated Sharpe against every try in the same group set (114) and against all 570 tries; the
  stricter, all 570, is the one to quote (DEFAULT). PBO per group set, over its 114 tries.

Only dev rows are read (scoring.load_dev). Usage: python solo.py [data folder]
Writes results/solo_summary.csv (one line per try), solo_folds.csv, solo_buckets.csv,
solo_daily.csv (daily P&L of every try, one column each), solo_picks.csv (one line per family and
group set) and solo_report.md (the short summary, also printed).
"""
import os
import sys
import time

import numpy as np
import pandas as pd

import features as ft
import scoring as sc

GROUP_SETS = ("all", 1, 2, 3, 4)
DIRECTIONS = (sc.MOMENTUM, sc.REVERSAL)


def try_name(col, direction, group):
    return f"{col}|{direction}|{group}"


def run(folder):
    t0 = time.time()
    dev = sc.load_dev(folder)
    F, cat = ft.compute(dev.X)
    vote_cols = ft.voting(cat)
    info = cat.set_index("name")
    summary, folds, buckets, daily = [], [], [], {}
    n_done, n_all = 0, len(vote_cols) * len(DIRECTIONS) * len(GROUP_SETS)
    for group in GROUP_SETS:
        mask = None if group == "all" else dev.group == group
        for col in vote_cols:
            x = F[col].to_numpy()
            for direction in DIRECTIONS:
                r = sc.evaluate(dev, x=x, direction=direction, mask=mask)
                c = info.loc[col]
                tag = {"name": col, "family": c["family"], "feature": int(c["feature"]),
                       "variant": c["variant"], "k": c["k"], "level": c["level"],
                       "direction": direction, "group": group}
                summary.append({**tag, **r["summary"]})
                folds.append(r["folds"].assign(**tag))
                buckets.append(r["buckets"].assign(**tag))
                daily[try_name(col, direction, group)] = r["daily"].set_index("TS")["pnl"]
                n_done += 1
            if n_done % 40 == 0 or n_done == n_all:
                print(f"  {n_done}/{n_all} tries, {time.time() - t0:.0f} s", flush=True)

    summary = pd.DataFrame(summary)
    add_dsr_pbo(summary, daily)
    picks = pick_families(summary)

    out = os.path.join(sc.HERE, "results")
    os.makedirs(out, exist_ok=True)
    keys = ["name", "family", "feature", "variant", "k", "level", "direction", "group"]
    pd.concat(folds)[keys + list(folds[0].columns.drop(keys))].to_csv(os.path.join(out, "solo_folds.csv"), index=False)
    pd.concat(buckets)[keys + list(buckets[0].columns.drop(keys))].to_csv(os.path.join(out, "solo_buckets.csv"), index=False)
    summary.to_csv(os.path.join(out, "solo_summary.csv"), index=False)
    picks.to_csv(os.path.join(out, "solo_picks.csv"), index=False)
    dates = dev.dates[dev.dates["fold"] >= 0].set_index("TS")[["time", "fold"]]
    wide = dates.join(pd.DataFrame(daily)).reset_index()
    wide.to_csv(os.path.join(out, "solo_daily.csv"), index=False)
    text = report(dev, summary, picks, time.time() - t0)
    with open(os.path.join(out, "solo_report.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def add_dsr_pbo(summary, daily):
    """Deflated Sharpe of every try against its group set's tries and against all tries; PBO per group set."""
    per_date = {n: sc.sharpe_per_date(p.to_numpy()) for n, p in daily.items()}
    all_sr = list(per_date.values())
    names = [try_name(r.name, r.direction, r.group) for r in summary[["name", "direction", "group"]].itertuples(index=False)]
    dsr_set, dsr_all, sr0_set, sr0_all, pbo = [], [], [], [], []
    pbo_of = {}
    for group in GROUP_SETS:
        cols = [n for n in daily if n.endswith(f"|{group}")]
        pbo_of[group] = sc.pbo(np.column_stack([daily[n].to_numpy() for n in cols]))
    for n, group in zip(names, summary["group"]):
        p = daily[n].to_numpy()
        set_sr = [per_date[m] for m in daily if m.endswith(f"|{group}")]
        a, a0 = sc.deflated_sharpe(p, set_sr)
        b, b0 = sc.deflated_sharpe(p, all_sr)
        dsr_set.append(a); sr0_set.append(a0); dsr_all.append(b); sr0_all.append(b0)
        pbo.append(pbo_of[group])
    summary["tries_set"] = summary.groupby("group")["name"].transform("size")
    summary["dsr_set"], summary["dsr_set_sharpe_to_beat"] = dsr_set, sr0_set
    summary["tries_all"] = len(summary)
    summary["dsr_all"], summary["dsr_all_sharpe_to_beat"] = dsr_all, sr0_all
    summary["pbo_set"] = pbo


def floors_of(d):
    """(pick, {lookback: floor Sharpe}) for one direction of one family; no lookbacks gives one entry."""
    if d["k"].isna().all():
        return None, {None: d["sharpe"].iloc[0]}
    return sc.floor_pick(dict(zip(d["k"].astype(int), d["sharpe"])))


def pick_families(summary):
    """Per family and group set: the floor lookback for each direction, then the direction with the
    higher floor (momentum on a tie). One line per family and group set with the pick's numbers."""
    rows = []
    gate_cols = [c for c in summary.columns if c.startswith("gate_")]
    for (family, group), part in summary.groupby(["family", "group"], sort=False):
        res = {}
        for direction in DIRECTIONS:
            pick, floors = floors_of(part[part["direction"] == direction])
            f = floors[pick]
            res[direction] = (-np.inf if pd.isna(f) else f, pick, floors)
        direction = max(DIRECTIONS, key=lambda d: res[d][0])
        other = sc.REVERSAL if direction == sc.MOMENTUM else sc.MOMENTUM
        floor, pick, floors = res[direction]
        d = part[part["direction"] == direction]
        line = d.iloc[0] if pick is None else d[d["k"] == pick].iloc[0]
        rows.append({
            "family": family, "feature": line["feature"], "variant": line["variant"], "level": line["level"],
            "group": group, "direction": direction, "k": pick, "name": line["name"],
            "floor_sharpe": floor, "sharpe": line["sharpe"], "accuracy": line["accuracy"], "mean": line["mean"],
            "t": line["t"], "excess_mean": line["excess_mean"], "excess_t": line["excess_t"],
            "corr_always1": line["corr_always1"], "share_1": line["share_1"], "acc_1": line["acc_1"],
            "acc_0": line["acc_0"], "base_1": line["base_1"], "null": line["null"], "null_p": line["null_p"],
            "half_01_sharpe": line["half_01_sharpe"], "half_23_sharpe": line["half_23_sharpe"],
            **{c: line[c] for c in gate_cols}, "gates_passed": line["gates_passed"],
            "gates_total": line["gates_total"], "passed": bool(line["gates_passed"] == line["gates_total"]),
            "dsr_all": line["dsr_all"], "dsr_set": line["dsr_set"], "pbo_set": line["pbo_set"],
            "floors": "; ".join(f"{k}: {v:.2f}" for k, v in floors.items()),
            "other_direction_floor": res[other][0],
        })
    picks = pd.DataFrame(rows)
    picks["k"] = picks["k"].astype("Int64")
    return picks.sort_values(["group", "floor_sharpe"], ascending=[True, False], key=lambda s: s.astype(str)
                             if s.name == "group" else s).reset_index(drop=True)


def _fmt(v, d=2):
    return "-" if pd.isna(v) else f"{v:.{d}f}"


def report(dev, summary, picks, secs):
    """The short summary: what passed, the best floors, and the multiple-testing numbers."""
    base_path = os.path.join(sc.HERE, "results", "baselines_summary.csv")
    base = pd.read_csv(base_path) if os.path.exists(base_path) else None
    lines = ["# Step 2: solo test", "",
             f"- {len(summary)} tries: {summary['name'].nunique()} voting columns x 2 directions x 5 group sets "
             f"(all groups, then each group). {dev.in_folds.sum():,} fold rows on "
             f"{(dev.dates['fold'] >= 0).sum()} dates; dev only. {secs / 60:.1f} min.",
             "- Pick per family: lookback on the floor (neighbouring lookbacks), then the direction with the "
             "higher floor. Passed = all 7 gates at the pick.",
             "- DSR is against all 570 tries; PBO is per group set (114 tries).", ""]
    for group in GROUP_SETS:
        p = picks[picks["group"].astype(str) == str(group)].sort_values("floor_sharpe", ascending=False)
        passed = p[p["passed"]]
        s = summary[summary["group"].astype(str) == str(group)]
        yard = ""
        if base is not None:
            b = base[(base["group"].astype(str) == str(group))].set_index("model")
            yard = (f" Yardsticks: always 1 Sharpe {_fmt(b.loc['always_1', 'sharpe'])}, "
                    f"sign(RET_1) momentum {_fmt(b.loc['sign_ret1_momentum', 'sharpe'])} "
                    f"({_fmt(b.loc['sign_ret1_momentum', 'accuracy'] * 100)}%).")
        title = "All groups (one direction for every group)" if group == "all" else f"Group {group}"
        lines += [f"## {title}", "",
                  f"- {len(passed)} of {len(p)} families pass all 7 gates. PBO {_fmt(s['pbo_set'].iloc[0])}.{yard}", ""]
        lines += ["| family | direction | k | floor Sharpe | Sharpe | accuracy % | excess t | corr always 1 | null p | gates | DSR |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for _, r in p.head(12).iterrows():
            lines.append(f"| {r['family']} | {r['direction']} | {'-' if pd.isna(r['k']) else int(r['k'])} | "
                         f"{_fmt(r['floor_sharpe'])} | {_fmt(r['sharpe'])} | {_fmt(r['accuracy'] * 100)} | "
                         f"{_fmt(r['excess_t'])} | {_fmt(r['corr_always1'])} | {_fmt(r['null_p'], 4)} | "
                         f"{int(r['gates_passed'])}/{int(r['gates_total'])} | {_fmt(r['dsr_all'], 3)} |")
        lines.append("")
    lines.append("Files: results/solo_summary.csv, solo_picks.csv, solo_folds.csv, solo_buckets.csv, solo_daily.csv")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
