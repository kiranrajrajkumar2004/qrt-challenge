"""Step 4, DRAFT: build the book from the members that passed in steps 2 and 3, then check it.

DRAFT: nothing here is frozen and no pick rule is written; both are Kiran's (plan step 4). Only dev
rows are read; the sealed block stays closed. DEFAULT marks a choice CLAUDE.md leaves open.

Members:
- Solo: every step 2 family pick that passed all 7 gates in its group set, at its picked lookback
  and direction (results/solo_picks.csv). A shared member ("all") votes on every row; a group's
  member votes only on that group's rows (DEFAULT).
- Pairs: every step 3 try that joins (results/pairs_written.csv, pairs_sweep.csv). A conditioner
  pair votes only on its active rows; P2 votes flipped by its partner.
- A vote is percentile - 0.5, flipped for reversal (scoring.vote); silent rows vote 0. The call is 1
  if the votes sum to 0 or more (scoring.book_calls).
Joining (CLAUDE.md "The book"):
- Candidates in order of floor Sharpe; a pair, which has no lookback to floor, uses its Sharpe.
  Each is measured on its own rows (DEFAULT).
- Start with the first. Each next candidate joins only if its daily P&L correlation with the book
  (over the dates both have) is under 0.4 and it raises the book's pooled Sharpe over every fold row
  (all groups). One pass, in order (DEFAULT).
Checks:
- The seven gates on the book (the halves gate included).
- Break it: remove the strongest member, the first one in (best floor Sharpe; DEFAULT), and score
  the rest; they must still pass the gates.
- Deflated Sharpe of the book against every try in steps 2 and 3 (DEFAULT); PBO over the
  candidates' daily P&L, a silent date counting 0 (DEFAULT).

Versions, for comparison only (the pick rule chooses among at most four; Kiran writes it):
the draft book; the same joining rule on step 2 members only (no pairs); on shared members only
(one direction for every group); and sign(RET_1) momentum alone, the step 1 bar.

Usage: python book.py [data folder]   (steps 2 and 3 must have run)
Writes results/book_draft_members.csv (every candidate and what happened to it), book_draft_folds.csv
(the book fold by fold, all groups and per group), book_draft_versions.csv and book_draft_report.md
(also printed).
"""
import os
import sys
import time

import numpy as np
import pandas as pd

import features as ft
import pairs as pr
import scoring as sc

GROUPS = (1, 2, 3, 4)


def candidates(dev, F):
    """Every member that passed in steps 2 and 3: name, x on its rows (NaN elsewhere), direction and
    the Sharpe it is ranked by."""
    res = os.path.join(sc.HERE, "results")
    out = []

    def rows_of(group):
        return np.ones(len(dev.y), bool) if str(group) == "all" else dev.group == int(group)

    solo = pd.read_csv(os.path.join(res, "solo_picks.csv"), dtype={"group": str})
    for _, r in solo[solo["passed"]].iterrows():
        x = np.where(rows_of(r["group"]), F[r["name"]].to_numpy(), np.nan)
        out.append({"name": f"{r['name']}|{r['group']}", "kind": "solo", "group": r["group"], "x": x,
                    "direction": r["direction"], "rank_sharpe": r["floor_sharpe"]})
    for file in ("pairs_written.csv", "pairs_sweep.csv"):
        t = pd.read_csv(os.path.join(res, file), dtype={"group": str})
        for _, r in t[t["joins"]].iterrows():
            rows = rows_of(r["group"])
            if r["half"] == "flip":
                x = pr.flipped(F[r["feature_col"]].to_numpy(), F[r["cond"]].to_numpy())
            else:
                rows = rows & pr.in_half(F[r["cond"]].to_numpy(), r["half"])
                x = F[r["feature_col"]].to_numpy()
            out.append({"name": f"{r['pair']}|{r['group']}", "kind": r["kind"], "group": r["group"],
                        "x": np.where(rows, x, np.nan), "direction": r["direction"], "rank_sharpe": r["sharpe"]})
    return sorted(out, key=lambda c: -c["rank_sharpe"])


def own_daily(dev, c):
    """A candidate's daily P&L on its own rows."""
    rows = ~np.isnan(c["x"])
    return sc.daily(dev, sc.feature_calls(c["x"], c["direction"]), mask=rows).set_index("TS")["pnl"]


def book_daily(dev, members):
    calls = sc.book_calls([sc.vote(m["x"], m["direction"]) for m in members])
    return calls, sc.daily(dev, calls).set_index("TS")["pnl"]


def build(dev, cands, corr_max=sc.CORR_MAX):
    """The joining rule. Returns the members and one line per candidate saying what happened."""
    members, steps = [], []
    book_pnl, book_sharpe = None, np.nan
    for i, c in enumerate(cands):
        line = {"order": i + 1, "name": c["name"], "kind": c["kind"], "group": c["group"],
                "direction": c["direction"], "rank_sharpe": c["rank_sharpe"]}
        if not members:
            members.append(c)
            _, book_pnl = book_daily(dev, members)
            book_sharpe = sc.stats(book_pnl.to_numpy())["sharpe"]
            steps.append({**line, "corr_with_book": np.nan, "book_sharpe_before": np.nan,
                          "book_sharpe_after": book_sharpe, "joined": True, "why": "first: best floor Sharpe"})
            continue
        mine = own_daily(dev, c)
        both = mine.index.intersection(book_pnl.index)
        corr = sc._corr(mine.loc[both].to_numpy(), book_pnl.loc[both].to_numpy())
        _, trial = book_daily(dev, members + [c])
        after = sc.stats(trial.to_numpy())["sharpe"]
        ok_corr, ok_up = (not np.isnan(corr)) and corr < corr_max, after > book_sharpe
        joined = ok_corr and ok_up
        why = "joined" if joined else ("correlated with the book" if not ok_corr else "does not raise the book's Sharpe")
        steps.append({**line, "corr_with_book": corr, "book_sharpe_before": book_sharpe,
                      "book_sharpe_after": after, "joined": joined, "why": why})
        if joined:
            members.append(c)
            book_pnl, book_sharpe = trial, after
    return members, pd.DataFrame(steps)


def all_trial_sharpes():
    """Per-date Sharpe of every try in steps 2 and 3, for the deflated Sharpe."""
    res = os.path.join(sc.HERE, "results")
    s = [pd.read_csv(os.path.join(res, f))["sharpe"] for f in ("solo_summary.csv", "pairs_written.csv", "pairs_sweep.csv")]
    return (pd.concat(s).dropna() / np.sqrt(sc.ANNUAL)).tolist()


def run(folder):
    t0 = time.time()
    dev = sc.load_dev(folder)
    F, _ = ft.compute(dev.X)
    cands = candidates(dev, F)
    members, steps = build(dev, cands)
    calls, pnl = book_daily(dev, members)
    res = sc.evaluate(dev, calls=calls)
    folds = [res["folds"].assign(group="all")]
    for g in GROUPS:
        folds.append(sc.fold_table(dev, calls, mask=dev.group == g).assign(group=g))
    rest = members[1:]
    if rest:
        rcalls, _ = book_daily(dev, rest)
        broken = sc.evaluate(dev, calls=rcalls)["summary"]
    else:
        broken = None
    dsr, sr0 = sc.deflated_sharpe(pnl.to_numpy(), all_trial_sharpes())
    cand_pnl = np.column_stack([own_daily(dev, c).reindex(pnl.index).fillna(0).to_numpy() for c in cands])
    pbo = sc.pbo(cand_pnl) if len(cands) > 1 else np.nan
    sign = {"name": "f12|all", "kind": "solo", "group": "all", "x": F["f12"].to_numpy(),
            "direction": sc.MOMENTUM, "rank_sharpe": np.nan}
    versions = versions_table(dev, {
        "draft book": members,
        "no pairs": build(dev, [c for c in cands if c["kind"] == "solo"])[0],
        "shared members only": build(dev, [c for c in cands if str(c["group"]) == "all"])[0],
        "sign(RET_1) momentum alone": [sign],
    })

    out = os.path.join(sc.HERE, "results")
    steps.to_csv(os.path.join(out, "book_draft_members.csv"), index=False)
    versions.to_csv(os.path.join(out, "book_draft_versions.csv"), index=False)
    fl = pd.concat(folds)
    fl[["group"] + [c for c in fl.columns if c != "group"]].to_csv(os.path.join(out, "book_draft_folds.csv"), index=False)
    text = report(res, fl, steps, broken, members, dsr, sr0, pbo, time.time() - t0, versions)
    with open(os.path.join(out, "book_draft_report.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def versions_table(dev, books):
    """One line per version: its members and how it does on the folds (all groups)."""
    rows = []
    for name, members in books.items():
        calls, _ = book_daily(dev, members)
        r = sc.evaluate(dev, calls=calls)
        acc = r["folds"].set_index("fold")["accuracy"] * 100
        exc = r["folds"].set_index("fold")["excess_t"]
        s = r["summary"]
        rows.append({"version": name, "members": len(members), "member_names": "; ".join(m["name"] for m in members),
                     "accuracy": s["accuracy"], "sharpe": s["sharpe"], "excess_t": s["excess_t"],
                     "corr_always1": s["corr_always1"], "gates": f"{int(s['gates_passed'])}/{int(s['gates_total'])}",
                     **{f"acc_f{f}": acc[f] for f in sc.FOLDS}, **{f"excess_t_f{f}": exc[f] for f in sc.FOLDS},
                     "half_01_sharpe": s["half_01_sharpe"], "half_23_sharpe": s["half_23_sharpe"]})
    return pd.DataFrame(rows)


def _fmt(v, d=2):
    return "-" if pd.isna(v) else f"{v:.{d}f}"


def report(res, fl, steps, broken, members, dsr, sr0, pbo, secs, versions):
    s = res["summary"]
    base = pd.read_csv(os.path.join(sc.HERE, "results", "baselines_summary.csv"), dtype={"group": str})
    b = base[base["group"] == "all"].set_index("model")
    gate_cols = [c for c in s if c.startswith("gate_")]
    failed = [c[5:] for c in gate_cols if not s[c]]
    lines = ["# Step 4 DRAFT: the book", "",
             "DRAFT: nothing is frozen and no pick rule is written (Kiran's call). Dev folds only; sealed block closed.", "",
             f"- {len(steps)} candidates passed steps 2-3; {len(members)} joined the book. {secs:.0f} s.",
             f"- Book, all groups, four folds pooled: accuracy {_fmt(s['accuracy'] * 100)}%, Sharpe {_fmt(s['sharpe'])}, "
             f"t {_fmt(s['t'])}, excess over always 1 t {_fmt(s['excess_t'])}, corr with always 1 {_fmt(s['corr_always1'])}.",
             f"- Yardsticks: always 1 {_fmt(b.loc['always_1', 'accuracy'] * 100)}% (Sharpe {_fmt(b.loc['always_1', 'sharpe'])}), "
             f"sign(RET_1) momentum {_fmt(b.loc['sign_ret1_momentum', 'accuracy'] * 100)}% "
             f"(Sharpe {_fmt(b.loc['sign_ret1_momentum', 'sharpe'])}).",
             f"- Gates: {int(s['gates_passed'])}/{int(s['gates_total'])}" + (f" (failed: {', '.join(failed)})" if failed else "")
             + f". Halves: folds 0-1 Sharpe {_fmt(s['half_01_sharpe'])}, folds 2-3 {_fmt(s['half_23_sharpe'])}.",
             (f"- Break it (without {members[0]['name']}): Sharpe {_fmt(broken['sharpe'])}, gates "
              f"{int(broken['gates_passed'])}/{int(broken['gates_total'])}." if broken is not None
              else "- Break it: the book has one member, so nothing is left."),
             f"- Deflated Sharpe against all {len(all_trial_sharpes())} tries of steps 2-3: {_fmt(dsr, 3)} "
             f"(Sharpe to beat {_fmt(sr0 * np.sqrt(sc.ANNUAL))}). PBO over the candidates: {_fmt(pbo)}.", "",
             "## Accuracy by fold (%)", "", "| group | fold 0 | fold 1 | fold 2 | fold 3 | all |", "| --- | --- | --- | --- | --- | --- |"]
    for g, part in fl.groupby("group", sort=False):
        acc = part.set_index("fold")["accuracy"] * 100
        lines.append(f"| {g} | " + " | ".join(_fmt(acc.get(f, np.nan)) for f in (0, 1, 2, 3, "all")) + " |")
    lines += ["", "## Versions, for comparison only (Kiran writes the pick rule)", "",
              "| version | members | accuracy % | Sharpe | excess t | excess t by fold | gates |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for _, v in versions.iterrows():
        lines.append(f"| {v['version']} | {v['members']} | {_fmt(v['accuracy'] * 100)} | {_fmt(v['sharpe'])} | "
                     f"{_fmt(v['excess_t'])} | " + " / ".join(_fmt(v[f'excess_t_f{f}'], 1) for f in sc.FOLDS)
                     + f" | {v['gates']} |")
    lines += ["", "## Candidates in joining order", "",
              "| # | candidate | direction | rank Sharpe | corr with book | book Sharpe after | joined | why |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in steps.iterrows():
        lines.append(f"| {r['order']} | {r['name']} | {r['direction']} | {_fmt(r['rank_sharpe'])} | {_fmt(r['corr_with_book'])} | "
                     f"{_fmt(r['book_sharpe_after'])} | {'yes' if r['joined'] else 'no'} | {r['why']} |")
    lines.append("\nFiles: results/book_draft_members.csv, book_draft_folds.csv")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
