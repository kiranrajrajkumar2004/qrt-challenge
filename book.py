"""Step 4: build the book inside one picking window (rule 3) from the members that passed steps 2 and 3
on the same window. walkforward.py runs it for each fold's window and each version, then scores the
fold with the book. DEFAULT marks a choice CLAUDE.md leaves open; Kiran can change it.

Members (a member is a spec: kind, group set, feature column, direction, and for a pair its
conditioner and half or "flip"):
- Solo: every step 2 family pick with joins_book (all eight gates; a preset only as its z-score
  family, when all three presets passed in one direction), at its lookback and direction.
- Pairs: every step 3 written pair or sweep pair with joins_book. A conditioner pair votes only in
  its half; a flip pair (P2, P5) votes flipped by its partner.
- A shared member ("all") votes on every row; a group's member votes only on that group's rows
  (DEFAULT). A per-group member needs its group present in all three blocks of the window
  (walkforward.eligible_groups); otherwise that group gets shared members only.
- A vote is percentile - 0.5, flipped for reversal (scoring.vote); silent rows vote 0. The call is 1
  if the votes sum to 0 or more (scoring.book_calls).
- Fix 2 (8 Dec): given a fallback (walkforward.py passes sign(RET_1)), a row where every member is
  silent takes the fallback's call, in the window (P&L, correlations, joining) and on the fold, so a
  book with no members is exactly the fallback. Silent means a vote of 0: no reading, or a reading
  of exactly 0.5 (DEFAULT, as in the 60/40 gate). Without a fallback the 7 Dec rule stands: such a
  row calls 1, and a book with no members calls 1 everywhere (kept so the first walk-forward's
  notes reproduce).
Versions (CLAUDE.md "Versions and the pick rule"): V2 takes shared candidates only (solo, written
pairs and sweep pairs whose group set is "all"); V3 takes every candidate; V4 is V3 without the
sweep pairs. V1, sign(RET_1), has no book (walkforward.py).
Joining (CLAUDE.md "The book"), all on the window:
- Candidates in order of floor Sharpe; a pair, which has no lookback to floor, uses its Sharpe.
  Each is measured on its own rows (DEFAULT).
- Start with the first. Each next candidate joins only if its daily P&L correlation with the book
  (over the dates both have) is under 0.4 and it raises the book's pooled Sharpe over every window
  row (all groups). One pass, in order (DEFAULT).
- The strongest member, for break-it, is the first one in (best floor Sharpe; DEFAULT).

Library only: python walkforward.py runs it.
"""
import numpy as np
import pandas as pd

import pairs as pr
import scoring as sc

VERSIONS_BUILT = ("V2", "V3", "V4")


def candidates(picks, written, sweep, eligible):
    """Every member that passed steps 2 and 3 in one window, as specs, best rank Sharpe first.
    eligible: the groups that may have their own members."""
    allowed = {"all", *(str(g) for g in eligible)}
    out = []
    for _, r in picks[picks["joins_book"]].iterrows():
        out.append({"name": f"{r['name']}|{r['group']}", "kind": "solo", "group": str(r["group"]),
                    "feature_col": r["name"], "k": r["k"], "direction": r["direction"], "cond": None,
                    "half": None, "rank_sharpe": r["floor_sharpe"], "window_sharpe": r["sharpe"]})
    for t in (written, sweep):
        for _, r in t[t["joins_book"]].iterrows():
            out.append({"name": f"{r['pair']}|{r['group']}", "kind": r["kind"], "group": str(r["group"]),
                        "feature_col": r["feature_col"], "k": _k_of(r["feature_col"]), "direction": r["direction"],
                        "cond": r["cond"], "half": r["half"], "rank_sharpe": r["sharpe"], "window_sharpe": r["sharpe"]})
    out = [c for c in out if c["group"] in allowed]
    return sorted(out, key=lambda c: -c["rank_sharpe"])


def _k_of(col):
    return int(col.split("_k")[1]) if "_k" in col else pd.NA


def for_version(cands, version):
    """The candidates a version may use."""
    if version == "V2":
        return [c for c in cands if c["group"] == "all"]
    if version == "V3":
        return list(cands)
    if version == "V4":
        return [c for c in cands if c["kind"] != "sweep"]
    raise ValueError(f"unknown version {version!r}")


def member_x(m, cols, group):
    """A member's reading on every dev row: NaN outside its group and outside its conditioner's half."""
    rows = np.ones(len(group), bool) if m["group"] == "all" else group == int(m["group"])
    x = cols[m["feature_col"]]
    if m["half"] == "flip":
        x = pr.flipped(x, cols[m["cond"]])
    elif m["half"] in ("top", "bottom"):
        rows = rows & pr.in_half(cols[m["cond"]], m["half"])
    return np.where(rows, x, np.nan)


def with_x(cands, cols, group):
    return [{**c, "x": member_x(c, cols, group)} for c in cands]


def own_daily(dev, c):
    """A candidate's daily P&L on its own rows."""
    rows = ~np.isnan(c["x"])
    return sc.daily(dev, sc.feature_calls(c["x"], c["direction"]), mask=rows).set_index("TS")["pnl"]


def book_calls(members, n_rows, fallback=None):
    """The book's calls on every dev row. Without a fallback, rows with no votes call 1 (and an empty
    book calls 1 everywhere); with one, rows where every member is silent take its calls (fix 2)."""
    if not members:
        return np.ones(n_rows, dtype=np.int8) if fallback is None else np.asarray(fallback, dtype=np.int8).copy()
    votes = [sc.vote(m["x"], m["direction"]) for m in members]
    calls = sc.book_calls(votes)
    if fallback is not None:
        silent = np.all([v == 0 for v in votes], axis=0)
        calls = np.where(silent, np.asarray(fallback, dtype=np.int8), calls).astype(np.int8)
    return calls


def book_daily(dev, members, fallback=None):
    calls = book_calls(members, len(dev.y), fallback)
    return calls, sc.daily(dev, calls).set_index("TS")["pnl"]


def build(dev, cands, corr_max=sc.CORR_MAX, fallback=None):
    """The joining rule on dev's scored rows (the window). cands carry x. The first candidate starts
    the book; with a fallback, the book's P&L (for the correlations and the Sharpe) takes the
    fallback's calls where every member is silent. Returns the members and one line per candidate
    saying what happened."""
    members, steps = [], []
    book_pnl, book_sharpe = None, np.nan
    for i, c in enumerate(cands):
        line = {"order": i + 1, "name": c["name"], "kind": c["kind"], "group": c["group"],
                "direction": c["direction"], "rank_sharpe": c["rank_sharpe"]}
        if not members:
            members.append(c)
            _, book_pnl = book_daily(dev, members, fallback)
            book_sharpe = sc.stats(book_pnl.to_numpy())["sharpe"]
            steps.append({**line, "corr_with_book": np.nan, "book_sharpe_before": np.nan,
                          "book_sharpe_after": book_sharpe, "joined": True, "why": "first: best floor Sharpe"})
            continue
        mine = own_daily(dev, c)
        both = mine.index.intersection(book_pnl.index)
        corr = sc._corr(mine.loc[both].to_numpy(), book_pnl.loc[both].to_numpy())
        _, trial = book_daily(dev, members + [c], fallback)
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


def checks(dev, members, cands, trial_sharpes, draws=sc.NULL_DRAWS, fallback=None, balance_gate=False):
    """The book's numbers inside its window: the gates (with balance_gate, the 60/40 gate too: fix 3
    judges the whole book by the member gates), deflated Sharpe against every try of steps 2-3 on
    the window (per-date Sharpes), and PBO over the candidates' daily P&L (a silent date counts 0;
    DEFAULT)."""
    calls, pnl = book_daily(dev, members, fallback)
    s = sc.evaluate(dev, calls=calls, draws=draws, balance_gate=balance_gate)["summary"]
    dsr, sr0 = sc.deflated_sharpe(pnl.to_numpy(), list(trial_sharpes)) if members else (np.nan, np.nan)
    pbo = np.nan
    if len(cands) > 1:
        pbo = sc.pbo(np.column_stack([own_daily(dev, c).reindex(pnl.index).fillna(0).to_numpy() for c in cands]))
    return {**s, "dsr": dsr, "dsr_sharpe_to_beat": sr0 * np.sqrt(sc.ANNUAL) if members else np.nan, "pbo": pbo}


if __name__ == "__main__":
    raise SystemExit("book.py is a library now: run python walkforward.py (rule 3: pick on a window, never on the folds)")
