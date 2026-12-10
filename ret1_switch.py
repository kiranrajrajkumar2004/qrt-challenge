"""Momentum on or off (Kiran, 9 Dec, after the tier screen): sign(RET_1)'s edge has faded unevenly; in the last
third of dev, always 1 beat it in groups 2 and 3. Would switching between sign(RET_1) and always 1, picked on
recent days only, have beaten sign(RET_1)? An exploratory walk-forward on dev rows only (time 0-2015); the
embargo and the sealed block are never read. It picks nothing for the submission.

    python ret1_switch.py      -> results/ret1_switch_*.csv and results/ret1_switch_report.md   (seconds)

Walk-forward (the defaults discussed on 9 Dec; Kiran sets the real ones):
- A pick every 21 time slots, from slot 600. Each pick looks at the 600 slots just before it (no gap: Kiran,
  9 Dec) and is used for the next 21 slots.
- In each cell, the pick is whichever of sign(RET_1) and always 1 was right more often on the cell's rows in
  those 600 slots. A cell with rows on fewer than 100 dates in the window keeps sign(RET_1).
- Cells, one per version: V1 (sign(RET_1) everywhere, no pick); per group; per tier of today's move (the tiers of
  ret1_tiers.py, shared by the groups); per group and tier.
- Six books: the same picks, each used for 126 slots, so six are live at once. A cell follows the majority of
  the live picks; a tie keeps sign(RET_1).
Scored on slots 600-2015 against V1 on the same rows: accuracy, and the t over dates of the daily difference.
Also slots 600-1343 and 1344-2015 (the last third), and per group.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

import ret1_edge as e1
import ret1_moves as m1
import ret1_tiers as tr
import scoring as sc

START, WINDOW, STEP, HOLD6, MIN_DATES = 600, 600, 21, 126, 100
PARTS = (("slots 600-2015", (600, 2015)), ("slots 600-1343", (600, 1343)), ("last third, 1344-2015", (1344, 2015)))


def pick_table(dev, R, cell, n_cells):
    """For each pick k (at slot START + STEP k) and cell: 1 if always 1 beat sign(RET_1) in the window, else 0."""
    slot = dev.X["time"].to_numpy()
    n_slots = int(slot.max()) + 1
    idx = slot * n_cells + cell

    def per(values):
        return np.bincount(idx, weights=values, minlength=n_slots * n_cells).reshape(n_slots, n_cells)

    right = per(R.right.astype(float))
    one = per(dev.y.astype(float))
    rows = per(np.ones(R.n))
    first = pd.DataFrame(dict(d=dev.date, i=idx)).drop_duplicates()       # dates with rows, per (slot, cell)
    dates = np.bincount(first["i"], minlength=n_slots * n_cells).reshape(n_slots, n_cells)
    c = {k: np.vstack([np.zeros((1, n_cells)), np.cumsum(v, axis=0)]) for k, v in
         (("right", right), ("one", one), ("rows", rows), ("dates", dates))}
    picks = np.arange(START, n_slots, STEP)
    out = np.zeros((len(picks), n_cells), dtype=np.int8)
    for k, p in enumerate(picks):
        w = {name: c[name][p] - c[name][p - WINDOW] for name in c}
        ok = w["dates"] >= MIN_DATES
        out[k] = (ok & (w["one"] > w["right"])).astype(np.int8)
    return out


def calls(dev, R, cell, choice, six):
    """Each row's call: sign(RET_1), or always 1 where its cell's live pick(s) say so. Rows before START: V1."""
    slot = dev.X["time"].to_numpy()
    k = (slot - START) // STEP
    live = slot >= START
    if not six:
        use = np.zeros(R.n, dtype=bool)
        use[live] = choice[k[live], cell[live]] == 1
    else:
        votes, n = np.zeros(R.n), np.zeros(R.n)
        for back in range(HOLD6 // STEP):
            kk = k - back
            ok = live & (kk >= 0)
            votes[ok] += choice[kk[ok], cell[ok]]
            n[ok] += 1
        use = votes > n / 2
    return np.where(use, 1, R.call).astype(np.int8), use


def main():
    dev = sc.load_dev()
    R = e1.Rows(dev)
    tier = m1.bucket(R.r1, tr.TIERS)
    g0 = dev.group - 1
    versions = {"per group": (g0, 4), "per tier": (tier, 4), "per group and tier": (g0 * 4 + tier, 16)}
    slot = dev.X["time"].to_numpy()
    rt = R.right.astype(float)
    rows, picks_out = [], []
    for name, (cell, n_cells) in versions.items():
        choice = pick_table(dev, R, cell, n_cells)
        picks_out.append(pd.DataFrame(choice, columns=[f"cell_{j}" for j in range(n_cells)])
                         .assign(version=name, pick_slot=START + STEP * np.arange(len(choice))))
        for six in (False, True):
            call, use = calls(dev, R, cell, choice, six)
            right = (call == dev.y).astype(float)
            label = name + (", six books" if six else "")
            for g in m1.GROUP_NAMES:
                gm = m1.gmask(dev, g)
                for part, (a, b) in PARTS:
                    m = gm & (slot >= a) & (slot <= b)
                    _, d = e1.per_date(dev, right - rt, m)
                    rows.append(dict(version=label, group=g, part=part, rows=int(m.sum()),
                                     accuracy=float(right[m].mean()), v1=float(rt[m].mean()),
                                     always1=float(dev.y[m].mean()), share_always1=float(use[m].mean()),
                                     minus_v1=float((right - rt)[m].mean()), t=e1.tstat(d)))
    res = pd.DataFrame(rows)
    os.makedirs(e1.OUT, exist_ok=True)
    res.to_csv(e1.out("ret1_switch_scores.csv"), index=False)
    pd.concat(picks_out).to_csv(e1.out("ret1_switch_picks.csv"), index=False)
    with open(e1.out("ret1_switch_report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(res))
    print(res[res["group"] == "all"].round(4).to_string(index=False))
    print("wrote results/ret1_switch_report.md")


def report(res):
    head = ["version", "group"] + [h for part, _ in PARTS for h in (f"{part}: accuracy %", "V1 %", "minus V1, points",
                                                                     "t", "rows on always 1 %")]
    lines = []
    for (v, g), d in res.groupby(["version", "group"], sort=False):
        x = d.set_index("part")
        cells = [v, g]
        for part, _ in PARTS:
            r = x.loc[part]
            cells += [f"{100 * r['accuracy']:.2f}", f"{100 * r['v1']:.2f}", f"{100 * r['minus_v1']:+.2f}",
                      m1.tt(r["t"]), m1.pct(r["share_always1"])]
        lines.append(cells)
    return "\n".join(["# Momentum on or off: switching between sign(RET_1) and always 1, picked on recent days", "",
                      "Dev rows only (time 0-2015). The sealed block stays closed. Exploratory: it picks nothing for "
                      "the submission. Made by `python ret1_switch.py`; the method is in its docstring.", "",
                      tr.table(head, lines), "", "Files: results/ret1_switch_scores.csv, ret1_switch_picks.csv."]) + "\n"


if __name__ == "__main__":
    main()
