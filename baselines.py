"""Step 1 of the plan: score the baselines fold by fold and write results/baselines_*.csv.

Baselines: always 1; sign(RET_1) as momentum and as reversal; and QRT's example LightGBM
(benchmark_submission.ipynb) as a yardstick only, never a candidate. Each fold's LightGBM trains on
dev dates before the fold's first time minus 20. Only dev rows are read (scoring.load_dev).

Usage: python baselines.py [data folder]      (default: this script's folder)
"""
import os
import sys
import time

import numpy as np
import pandas as pd

import scoring as sc

R = [f"RET_{i}" for i in range(1, 21)]
S = [f"SIGNED_VOLUME_{i}" for i in range(1, 21)]
QRT_PARAMS = {"objective": "mse", "metric": "mse", "seed": 42, "verbosity": -1,
              "learning_rate": 1e-2, "max_depth": 3,
              # QRT used num_threads 50. A fixed 8 threads with deterministic=True makes the same trees on both PCs.
              "num_threads": 8, "deterministic": True, "force_row_wise": True}
QRT_ROUNDS = 500
GROUP_SETS = ("all", 1, 2, 3, 4)
ROLE = {"always_1": "yardstick", "sign_ret1_momentum": "baseline",
        "sign_ret1_reversal": "baseline", "qrt_lgbm": "yardstick"}
FAMILY = {"always_1": "always_1", "sign_ret1_momentum": "sign_ret1",
          "sign_ret1_reversal": "sign_ret1", "qrt_lgbm": "qrt_lgbm"}


def qrt_features(X):
    """QRT's 53 benchmark features in the notebook's order: per row, plus means over the same TS."""
    avg = {i: X[R[:i]].mean(axis=1) for i in (3, 5, 10, 15, 20)}
    F = X[R + S + ["MEDIAN_DAILY_TURNOVER"]].copy()
    for i, a in avg.items():
        F[f"AVERAGE_PERF_{i}"] = a
    for i, a in avg.items():
        F[f"ALLOCATIONS_AVERAGE_PERF_{i}"] = a.groupby(X["TS"]).transform("mean")
    F["STD_PERF_20"] = X[R].std(axis=1)
    F["ALLOCATIONS_STD_PERF_20"] = F["STD_PERF_20"].groupby(X["TS"]).transform("mean")
    return F


def qrt_calls(dev):
    """Walk-forward QRT LightGBM: one model per fold, trained before the fold; calls 1 when it predicts > 0."""
    import lightgbm as lgb
    F = qrt_features(dev.X)
    calls = np.zeros(len(F), dtype=np.int8)            # rows outside the folds are never scored
    for f in sc.FOLDS:
        train, val = sc.train_rows(dev, f), dev.fold == f
        model = lgb.train(QRT_PARAMS, lgb.Dataset(F[train], label=dev.target[train]),
                          num_boost_round=QRT_ROUNDS)
        calls[val] = model.predict(F[val]) > 0
    return calls


def run(folder):
    t0 = time.time()
    dev = sc.load_dev(folder)
    sign = np.sign(dev.X["RET_1"].to_numpy())
    x_sign = np.where(np.isnan(sign), 0.5, (sign + 1) / 2)    # up 1, down 0, flat or missing 0.5
    strategies = {
        "always_1": {"calls": np.ones(len(dev.y), dtype=np.int8)},
        "sign_ret1_momentum": {"x": x_sign, "direction": sc.MOMENTUM},
        "sign_ret1_reversal": {"x": x_sign, "direction": sc.REVERSAL},
        "qrt_lgbm": {"calls": qrt_calls(dev)},
    }
    folds, buckets, summary, daily = [], [], [], {}
    for group in GROUP_SETS:
        mask = None if group == "all" else dev.group == group
        res = {name: sc.evaluate(dev, mask=mask, **s) for name, s in strategies.items()}
        for name, r in res.items():
            tag = {"model": name, "group": group}
            folds.append(r["folds"].assign(**tag))
            if r["buckets"] is not None:
                buckets.append(r["buckets"].assign(**tag))
            summary.append({**tag, "role": ROLE[name], "family": FAMILY[name], **r["summary"]})
            if group == "all":
                daily[name] = r["daily"]
        # deflated Sharpe within each family of tries, and PBO where a family has more than one try
        for fam in set(FAMILY.values()):
            names = [n for n in strategies if FAMILY[n] == fam]
            pnl = {n: res[n]["daily"]["pnl"].to_numpy() for n in names}
            tries = [sc.sharpe_per_date(p) for p in pnl.values()]
            fam_pbo = sc.pbo(np.column_stack(list(pnl.values())))
            for row in summary[-len(strategies):]:
                if row["family"] == fam:
                    row["tries"] = len(names)
                    row["dsr"], row["dsr_sharpe_to_beat"] = sc.deflated_sharpe(pnl[row["model"]], tries)
                    row["pbo"] = fam_pbo

    out = os.path.join(sc.HERE, "results")
    os.makedirs(out, exist_ok=True)
    folds = pd.concat(folds)[["model", "group", *folds[0].columns[:-2]]]
    buckets = pd.concat(buckets)[["model", "group", *buckets[0].columns[:-2]]]
    summary = pd.DataFrame(summary)
    first = daily["always_1"]
    wide = first[["TS", "time", "fold", "rows"]].assign(
        always_1=first["always1"], **{n: d["pnl"].to_numpy() for n, d in daily.items() if n != "always_1"})
    folds.to_csv(os.path.join(out, "baselines_folds.csv"), index=False)
    buckets.to_csv(os.path.join(out, "baselines_buckets.csv"), index=False)
    summary.to_csv(os.path.join(out, "baselines_summary.csv"), index=False)
    wide.to_csv(os.path.join(out, "baselines_daily.csv"), index=False)
    report(dev, folds, summary, time.time() - t0)


def report(dev, folds, summary, secs):
    """A short printed summary: the always 1 check, then every model on all groups."""
    by_fold = pd.Series(dev.y).groupby(dev.fold).mean() * 100
    print(f"Step 1 baselines: {dev.in_folds.sum():,} rows on {dev.dates['fold'].ge(0).sum()} fold dates; "
          f"dev only, embargo and sealed never read. {secs:.0f} s.")
    print(f"Check, always 1 accuracy: dev {dev.y.mean() * 100:.2f}%, folds "
          + " / ".join(f"{by_fold[f]:.2f}" for f in sc.FOLDS) + "  (CLAUDE.md: 50.84%; 50.2 to 51.5%)")
    a = folds[folds["group"] == "all"]
    acc = a.pivot(index="model", columns="fold", values="accuracy") * 100
    s = summary[summary["group"] == "all"].set_index("model")
    names = list(s.index)
    view = pd.DataFrame({
        "acc% f0": acc[0], "f1": acc[1], "f2": acc[2], "f3": acc[3], "all": acc["all"],
        "P&L mean": s["mean"], "Sharpe": s["sharpe"], "t": s["t"], "excess t": s["excess_t"],
        "corr a1": s["corr_always1"], "null": s["null"], "null p": s["null_p"],
        "gates": s["gates_passed"].astype(str) + "/" + s["gates_total"].astype(str),
        "DSR": s["dsr"], "PBO": s["pbo"],
    }).loc[names]
    fmt = {"acc% f0": 2, "f1": 2, "f2": 2, "f3": 2, "all": 2, "P&L mean": 4, "Sharpe": 2, "t": 2,
           "excess t": 2, "corr a1": 2, "null p": 4, "DSR": 3, "PBO": 2}
    print("\nAll groups, four folds (P&L, Sharpe, t, nulls and gates pool the folds):")
    print(view.to_string(formatters={c: (lambda d: (lambda v: "-" if pd.isna(v) else f"{v:.{d}f}"))(d)
                                     for c, d in fmt.items()}))
    print("\nGates failed (all groups):")
    gate_cols = [c for c in s.columns if c.startswith("gate_")]
    for n in names:
        failed = [c[5:] for c in gate_cols if not s.loc[n, c]]
        print(f"  {n:20s} {', '.join(failed) if failed else 'none'}")
    print("\nResults: results/baselines_folds.csv, baselines_buckets.csv, baselines_summary.csv, baselines_daily.csv")


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else sc.HERE)
