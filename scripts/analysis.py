"""Estimated change effects and single-run shortcut error rates.

Part 1 (true effects): each change vs the reference (baseline + C00 pooled,
20 rounds of the identical agent), overall and per task type. Permutation test
that shuffles each task's outcomes between reference and change; Benjamini-Hochberg
across all change x scope cells. A null check compares C00 vs baseline the same way.

Part 2 (the shortcut): every pair (one reference round, one change round),
comparing 114-task totals. Each verdict is checked against the part-1 truth.

Usage: uv run python research/scripts/analysis.py
Writes research/analysis/true_effects.csv and research/analysis/shortcut.csv.
"""

import csv
from pathlib import Path

import numpy as np

RUNS = Path("research/runs")
OUT = Path("research/analysis")
CHANGES = ["C02", "C04", "C05", "C06", "C09", "C11", "C14", "C15", "C16", "C17", "C20", "C24", "C25"]
N_PERM = 10000
ALPHA = 0.05
THRESHOLDS = [2.0, 5.0]


def load(run):
    rows = list(csv.DictReader(open(RUNS / run / "per_task.csv")))
    rows.sort(key=lambda r: int(r["task_id"]))
    rounds = sorted((k for k in rows[0] if k.startswith("round_")), key=lambda k: int(k[6:]))
    return np.array([[int(r[k]) for k in rounds] for r in rows])


def task_types():
    rows = {r["task_id"]: r["task_type"] for r in csv.DictReader(open("research/task_types.csv"))}
    ids = sorted(rows, key=int)
    return np.array([rows[i] for i in ids])


def effect(chg, ref, mask):
    return 100 * (chg[mask].mean() - ref[mask].mean())


def perm_test(chg, ref, mask, rng):
    """Two-sided p-value for the per-scope mean difference, shuffling within each task."""
    c, r = chg[mask], ref[mask]
    pooled = np.concatenate([r, c], axis=1)
    n_ref = r.shape[1]
    obs = abs(c.mean() - r.mean())
    hits = 0
    for _ in range(N_PERM):
        idx = rng.permuted(np.tile(np.arange(pooled.shape[1]), (pooled.shape[0], 1)), axis=1)
        shuffled = np.take_along_axis(pooled, idx, axis=1)
        hits += abs(shuffled[:, n_ref:].mean() - shuffled[:, :n_ref].mean()) >= obs - 1e-12
    return (hits + 1) / (N_PERM + 1)


def bh(pvals):
    p = np.asarray(pvals)
    order = np.argsort(p)
    q = np.empty_like(p)
    prev = 1.0
    for rank, i in enumerate(order[::-1]):
        k = len(p) - rank
        prev = min(prev, p[i] * len(p) / k)
        q[i] = prev
    return q


def label(eff, q):
    if q >= ALPHA:
        return "none"
    return "help" if eff > 0 else "hurt"


def true_effects(ref, changes, types, rng):
    scopes = ["overall"] + sorted(set(types))
    rows = []
    for name, chg in changes.items():
        for s in scopes:
            mask = np.ones(len(types), bool) if s == "overall" else types == s
            rows.append(
                {
                    "change": name,
                    "scope": s,
                    "tasks": int(mask.sum()),
                    "ref": round(100 * ref[mask].mean(), 1),
                    "chg": round(100 * chg[mask].mean(), 1),
                    "effect": round(effect(chg, ref, mask), 1),
                    "p": perm_test(chg, ref, mask, rng),
                }
            )
    for r, q in zip(rows, bh([r["p"] for r in rows]), strict=True):
        r["q"] = q
        r["truth"] = label(r["effect"], q)
    return rows


def verdict(diff, theta):
    if diff <= -theta:
        return "hurt"
    if diff >= theta:
        return "help"
    return "none"


def shortcut(ref, changes, truth):
    ref_totals = 100 * ref.mean(axis=0)
    rows = []
    for name, chg in changes.items():
        chg_totals = 100 * chg.mean(axis=0)
        diffs = (chg_totals[None, :] - ref_totals[:, None]).ravel()
        overall = truth[(name, "overall")]
        hidden = sorted(s for (c, s), t in truth.items() if c == name and s != "overall" and t == "hurt")
        for theta in THRESHOLDS:
            v = np.array([verdict(d, theta) for d in diffs])
            rows.append(
                {
                    "change": name,
                    "theta": theta,
                    "truth_overall": overall,
                    "truly_hurt_types": " ".join(hidden) or "-",
                    "pairs": len(v),
                    "said_hurt": round((v == "hurt").mean(), 3),
                    "said_none": round((v == "none").mean(), 3),
                    "said_help": round((v == "help").mean(), 3),
                    "wrong": round((v != overall).mean(), 3),
                    "min_diff": round(diffs.min(), 1),
                    "max_diff": round(diffs.max(), 1),
                }
            )
    return rows


def write(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(0)
    types = task_types()
    base, c00 = load("step2-baseline"), load("change-C00")
    ref = np.concatenate([base, c00], axis=1)
    changes = {c: load(f"change-{c}") for c in CHANGES}

    null_rows = true_effects(base, {"C00": c00}, types, rng)
    print("Null check (C00 vs baseline; should find nothing):")
    for r in null_rows:
        print(f"  {r['scope']:20s} effect={r['effect']:+6.1f} p={r['p']:.3f} q={r['q']:.3f} -> {r['truth']}")

    rows = true_effects(ref, changes, types, rng)
    write(rows + [dict(r, change="C00-null") for r in null_rows], OUT / "true_effects.csv")
    print("\nTrue effects (q < 0.05 after BH over all cells):")
    for r in rows:
        if r["truth"] != "none" or r["scope"] == "overall":
            print(
                f"  {r['change']} {r['scope']:20s} {r['ref']:5.1f} -> {r['chg']:5.1f} "
                f"effect={r['effect']:+6.1f} p={r['p']:.4f} q={r['q']:.3f} -> {r['truth']}"
            )

    truth = {(r["change"], r["scope"]): r["truth"] for r in rows}
    sc = shortcut(ref, changes, truth)
    write(sc, OUT / "shortcut.csv")
    print("\nShortcut (one reference round vs one change round, 200 pairs per change):")
    for r in sc:
        print(
            f"  {r['change']} theta={r['theta']:.0f} truth={r['truth_overall']:4s} "
            f"said hurt/none/help = {r['said_hurt']:.2f}/{r['said_none']:.2f}/{r['said_help']:.2f} "
            f"wrong={r['wrong']:.2f} range=[{r['min_diff']:+.1f},{r['max_diff']:+.1f}] hidden={r['truly_hurt_types']}"
        )


if __name__ == "__main__":
    main()
