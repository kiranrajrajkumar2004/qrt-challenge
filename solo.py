"""Step 2: the solo test of every voting feature x lookback x direction, shared and per group, inside
one picking window (rule 3). walkforward.py runs it for each fold's window.

Every voting column of features.py (57: 20 families with their lookbacks) is scored both ways,
momentum and reversal, on the window's rows: on all groups together ("all", one direction for every
group) and on each group alone. 57 x 2 x 5 = 570 tries. Each try gets everything in
scoring.evaluate on the window view (scoring.window): the block table, the right null, the halves
(the window's first 300 days against its last 300) and the eight gates, the 60/40 gate included.

Picks, per family (a feature variant over its lookbacks) and group set, all inside the window.
DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it.
- Lookback on the floor: scoring.floor_pick on the pooled Sharpe across neighbouring lookbacks.
- Direction: the one with the higher floor (DEFAULT).
- A family passes when its pick passes all eight gates.
- All presets must pass (8 Dec): features 4 and 13 each count as one idea. The idea passes only if
  its three presets (pct, z, mm) all pass at their own picks, in the same direction; then only the
  z-score family may join the book (joins_book).
- Deflated Sharpe against every try in the same group set (114) and against all 570 tries; PBO per
  group set, over its 114 tries. All on the window's dates.

Library only: python walkforward.py runs it (picking on the four folds themselves broke rule 3).
"""
import numpy as np
import pandas as pd

import scoring as sc

GROUP_SETS = ("all", 1, 2, 3, 4)
DIRECTIONS = (sc.MOMENTUM, sc.REVERSAL)
PRESET_IDEAS = {"f04": ("f04pct", "f04z", "f04mm"), "f13": ("f13pct", "f13z", "f13mm")}
IDEA_OF = {fam: idea for idea, fams in PRESET_IDEAS.items() for fam in fams}
Z_FAMILY = {idea: fams[1] for idea, fams in PRESET_IDEAS.items()}


def try_name(col, direction, group):
    return f"{col}|{direction}|{group}"


def solo_tries(wdev, cols, cat, group, draws=sc.NULL_DRAWS):
    """Every voting column x direction in one group set, scored on the window's rows.
    cols: feature name -> values on every dev row. Returns (summary lines, daily P&L by try name)."""
    info = cat.set_index("name")
    mask = None if group == "all" else wdev.group == group
    lines, daily = [], {}
    for col in cat.loc[cat["role"] == "vote", "name"]:
        c = info.loc[col]
        for direction in DIRECTIONS:
            r = sc.evaluate(wdev, x=cols[col], direction=direction, mask=mask, draws=draws, balance_gate=True)
            lines.append({"name": col, "family": c["family"], "feature": int(c["feature"]), "variant": c["variant"],
                          "k": c["k"], "level": c["level"], "direction": direction, "group": group,
                          **r["summary"],
                          **{f"block{b}_mean": m for b, m in zip(wdev.segments, r["folds"]["mean"])}})
            daily[try_name(col, direction, group)] = r["daily"].set_index("TS")["pnl"]
    return lines, daily


def finish(lines, daily):
    """All tries of one window -> (summary with DSR and PBO, picks with the all-presets gate)."""
    summary = pd.DataFrame(lines)
    add_dsr_pbo(summary, daily)
    return summary, apply_presets(pick_families(summary))


def add_dsr_pbo(summary, daily):
    """Deflated Sharpe of every try against its group set's tries and against all tries; PBO per group set."""
    per_date = {n: sc.sharpe_per_date(p.to_numpy()) for n, p in daily.items()}
    all_sr = list(per_date.values())
    names = [try_name(r.name, r.direction, r.group) for r in summary[["name", "direction", "group"]].itertuples(index=False)]
    dsr_set, dsr_all, sr0_set, sr0_all, pbo = [], [], [], [], []
    pbo_of = {}
    for group in summary["group"].unique():
        cols = [n for n in daily if n.endswith(f"|{group}")]
        pbo_of[group] = sc.pbo(np.column_stack([daily[n].to_numpy() for n in cols]))   # same dates, in time order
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
            "corr_always1": line["corr_always1"], "share_1": line["share_1"], "balance": line["balance"],
            "acc_1": line["acc_1"], "acc_0": line["acc_0"], "base_1": line["base_1"], "null": line["null"],
            "null_p": line["null_p"], "half_01_sharpe": line["half_01_sharpe"], "half_23_sharpe": line["half_23_sharpe"],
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


def apply_presets(picks):
    """The all-presets gate. Adds idea (f04 or f13 for a preset, else the family), idea_passed (its
    three presets all pass, in one direction; for other families, passed) and joins_book (a preset
    joins only as its z-score family, and only when its idea passed)."""
    picks = picks.copy()
    picks["idea"] = picks["family"].map(IDEA_OF).fillna(picks["family"])
    picks["idea_passed"] = picks["passed"].astype(bool)
    for (idea, group), part in picks[picks["family"].isin(IDEA_OF)].groupby(["idea", "group"], sort=False):
        ok = (len(part) == 3 and set(part["family"]) == set(PRESET_IDEAS[idea])
              and bool(part["passed"].all()) and part["direction"].nunique() == 1)
        picks.loc[part.index, "idea_passed"] = ok
    is_preset = picks["family"].isin(IDEA_OF)
    is_z = picks["family"].isin(Z_FAMILY.values())
    picks["joins_book"] = np.where(is_preset, is_z & picks["idea_passed"], picks["passed"]).astype(bool)
    return picks


if __name__ == "__main__":
    raise SystemExit("solo.py is a library now: run python walkforward.py (rule 3: pick on a window, never on the folds)")
