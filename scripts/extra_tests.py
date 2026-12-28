"""Three extra tests on the saved runs.

Part A (per-type test at a fixed number of runs). After N change runs, z-test each task type once
(one-sided) and block if any type is worse after Benjamini-Hochberg correction across the types at
5%. Compared with totals and with the sequential gate on the same simulated experiments: the
identical agent and the planted hidden regressions, for both agent models.

Part B (does an effect differ between the two models?). C06's overall effect on gpt-4.1-mini minus
its effect on Qwen-3-32B, with a run-level bootstrap 95% interval and a permutation test that
shuffles each task's outcomes between reference and change within each model.

Part C (when does the gate wrongly block the unchanged agent?). Every ordered choice of 5 of C00's 10
real runs against the 10 real baseline runs, and the order in which C00 was actually run.

Usage: uv run python research/scripts/extra_tests.py
Writes per_type_test.csv, cross_model_test.csv and c00_order_test.csv in research/analysis/.
"""

import csv
import itertools
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import method_sim as ms  # noqa: E402

OUT = Path("research/analysis")
ALPHA = 0.05
RUNS = (5, 10)
BOOT = 20000
N_PERM = 10000
MODELS = {
    "gpt-4.1-mini": ("step2-baseline", "change-C00", "change-C06"),
    "qwen-3-32b": ("qwen-baseline", "qwen-change-C00", "qwen-change-C06"),
}

normal_cdf = np.vectorize(lambda z: 0.5 * math.erfc(-z / math.sqrt(2)))


def bh_blocks(p):
    """True for each row of p-values in which Benjamini-Hochberg rejects at least one."""
    n = p.shape[1]
    return (np.sort(p, axis=1) <= ALPHA * np.arange(1, n + 1) / n).any(axis=1)


def write(rows, name):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def reference(model):
    base, c00, _ = MODELS[model]
    return np.concatenate([ms.load(base), ms.load(c00)], axis=1)


def per_type_test(rng):
    types = ms.task_types()
    _, masks, _ = ms.scope_masks(types)
    rows = []
    for model in MODELS:
        p_ref = reference(model).mean(axis=1)
        cs = {b: ms.calibrate(p_ref, masks, b, rng) for b in RUNS}
        worlds = [("identical", p_ref)]
        worlds += [(f"planted-{t}-{d}", ms.planted_world(p_ref, types, t, d)) for t, d in ms.PLANTED]
        for name, p in worlds:
            ref, chg = ms.simulate(p_ref, p, rng)
            ref_sum = ref.sum(axis=2)
            row = {"model": model, "world": name}
            for n in RUNS:
                eff, se = ms.stats(ref_sum, chg[:, :, :n].sum(axis=2), n, masks)
                pvals = normal_cdf(eff / se)
                row[f"totals{n}_block"] = round(float((pvals[:, 0] < ALPHA).mean()), 3)
                row[f"types{n}_block"] = round(float(bh_blocks(pvals[:, 1:]).mean()), 3)
            for b in RUNS:
                blocked, rounds, _ = ms.gate(ref, chg, masks, cs[b], b)
                row[f"gate{b}_block"] = round(float(blocked.mean()), 3)
                row[f"gate{b}_rounds"] = round(float(rounds.mean()), 1)
            rows.append(row)
            print(row)
    return rows


def cross_model_test(rng):
    est, boot, null = [], [], []
    for model, (_, _, change) in MODELS.items():
        ref, chg = reference(model), ms.load(change)
        r, c = 100 * ref.mean(axis=0), 100 * chg.mean(axis=0)
        est.append(c.mean() - r.mean())
        draws = [rng.choice(x, size=(BOOT, len(x))).mean(axis=1) for x in (c, r)]
        boot.append(draws[0] - draws[1])
        pooled = np.concatenate([ref, chg], axis=1)
        n_ref = ref.shape[1]
        d = np.empty(N_PERM)
        for i in range(N_PERM):
            x = rng.permuted(pooled, axis=1)
            d[i] = 100 * (x[:, n_ref:].mean() - x[:, :n_ref].mean())
        null.append(d)
        print(f"C06 on {model}: {est[-1]:+.1f}")
    diff = est[0] - est[1]
    lo, hi = np.percentile(boot[0] - boot[1], [2.5, 97.5])
    p = (int((np.abs(null[0] - null[1]) >= abs(diff) - 1e-12).sum()) + 1) / (N_PERM + 1)
    row = {
        "change": "C06",
        "gpt41mini_effect": round(est[0], 1),
        "qwen_effect": round(est[1], 1),
        "difference": round(diff, 1),
        "ci_low": round(lo, 1),
        "ci_high": round(hi, 1),
        "p": round(p, 5),
    }
    print(row)
    return [row]


def c00_order_test(rng):
    budget = 5
    types = ms.task_types()
    scopes, masks, _ = ms.scope_masks(types)
    base, c00 = ms.load("step2-baseline"), ms.load("change-C00")
    c = ms.calibrate(reference("gpt-4.1-mini").mean(axis=1), masks, budget, rng)
    ref_sum = base.sum(axis=1)
    worst = {}  # the statistic after k runs depends only on which runs they are, not their order
    for k in range(1, budget + 1):
        for runs in itertools.combinations(range(c00.shape[1]), k):
            eff, se = ms.stats(ref_sum, c00[:, runs].sum(axis=1), k, masks)
            worst[runs] = eff / se
    stop = []
    for order in itertools.permutations(range(c00.shape[1]), budget):
        hits = [k for k in range(1, budget + 1) if worst[tuple(sorted(order[:k]))].min() < -c]
        stop.append(hits[0] if hits else 0)
    stop = np.array(stop)
    blocked = stop > 0
    actual = [k for k in range(1, budget + 1) if worst[tuple(range(k))].min() < -c]
    row = {
        "orders": len(stop),
        "boundary": round(c, 2),
        "blocked": round(float(blocked.mean()), 3),
        "mean_run_when_blocked": round(float(stop[blocked].mean()), 1),
        **{f"blocked_at_run_{k}": round(float((stop[blocked] == k).mean()), 2) for k in range(1, budget + 1)},
        "actual_order_blocked_at_run": actual[0] if actual else "",
        "actual_order_blocked_on": str(scopes[int(np.argmin(worst[tuple(range(actual[0]))]))]) if actual else "",
    }
    print(row)
    return [row]


def main():
    rng = np.random.default_rng(41)
    write(per_type_test(rng), "per_type_test.csv")
    write(cross_model_test(rng), "cross_model_test.csv")
    write(c00_order_test(rng), "c00_order_test.csv")


if __name__ == "__main__":
    main()
