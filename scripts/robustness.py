"""Replay methods on saved rounds; table of runs needed per task type.

Part A (real-data replay). Reference = the 10 real baseline rounds. "Change" rounds are real:
  - the 13 changes, and C00 (the identical agent, a true null);
  - planted hidden regressions in real data: C00's rounds with passes flipped to fails in one
    task type (expected drop D points) and the same number of fails flipped to passes in
    other types, so each round's total is unchanged.
Each draw takes a random 5 of the change's 10 rounds in random order (gate with a 5-round
budget) and a random (baseline round, change round) pair (the shortcut). The gate boundary is
the one calibrated in the simulation, so this checks the simulation's error rates on real data.

Part B (runs needed). For each task type, the smallest hidden drop that the gate blocks in
at least 80% of simulated experiments, for budgets of 3, 5 and 10 runs.
This uses a coarse grid of drops. The paper uses the 1-point grid from review_checks.py (runs_needed_fine.csv).

Usage: uv run python research/scripts/robustness.py
Writes research/analysis/replay.csv and research/analysis/runs_needed_coarse.csv.
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import method_sim as ms  # noqa: E402

OUT = Path("research/analysis")
DRAWS = 2000
BUDGET = 5
CHANGES = ["C00", "C02", "C04", "C05", "C06", "C09", "C11", "C14", "C15", "C16", "C17", "C20", "C24", "C25"]
PLANT = [("multi", 20), ("exchange", 20), ("cancel", 20), ("multi", 10), ("exchange", 10), ("cancel", 10)]
DROPS = [5, 10, 15, 20, 25, 30, 40, 50]
POWER = 0.8


def plant(rounds, types, target, drop, rng):
    out = rounds.copy()
    hit = types == target
    for r in range(out.shape[1]):
        col = out[:, r]
        passes = np.flatnonzero(hit & (col == 1))
        want = drop / 100 * hit.sum()
        q = min(1.0, want / len(passes)) if len(passes) else 0.0
        flip = passes[rng.random(len(passes)) < q]
        col[flip] = 0
        fails = np.flatnonzero(~hit & (col == 0))
        col[rng.choice(fails, size=min(len(flip), len(fails)), replace=False)] = 1
    return out


def replay(ref, chg, masks, c, rng):
    n_ref, n_chg = ref.shape[1], chg.shape[1]
    pick = np.array([rng.permutation(n_chg)[:BUDGET] for _ in range(DRAWS)])
    chg_draws = np.stack([chg[:, p] for p in pick])
    ref_draws = np.broadcast_to(ref, (DRAWS,) + ref.shape)
    ms.SIMS = DRAWS
    blocked, rounds, _ = ms.gate(ref_draws, chg_draws, masks, c, BUDGET)
    i, j = rng.integers(n_ref, size=DRAWS), rng.integers(n_chg, size=DRAWS)
    d = 100 * (chg[:, j].mean(axis=0) - ref[:, i].mean(axis=0))
    return (d <= -ms.THETA).mean(), blocked.mean(), rounds.mean()


def runs_needed(p_ref, types, scopes, masks, cs, rng):
    ms.SIMS = 2000
    table = {}
    for t in scopes[1:]:
        table[t] = {}
        for budget, c in cs.items():
            table[t][budget] = None
            for drop in DROPS:
                p_chg = ms.planted_world(p_ref, types, t, drop)
                true_drop = -100 * (p_chg - p_ref)[types == t].mean()
                ref, chg = ms.simulate(p_ref, p_chg, rng)
                blocked, _, _ = ms.gate(ref, chg, masks, c, budget)
                if blocked.mean() >= POWER:
                    table[t][budget] = round(true_drop)
                    break
    return table


def main():
    rng = np.random.default_rng(2)
    types = ms.task_types()
    scopes, masks, _ = ms.scope_masks(types)
    base = ms.load("step2-baseline")
    c00 = ms.load("change-C00")
    p_ref = np.concatenate([base, c00], axis=1).mean(axis=1)
    cs = {b: ms.calibrate(p_ref, masks, b, rng) for b in (3, 5, 10)}

    print(
        f"Part A: real-data replay (reference = 10 real baseline rounds; gate budget {BUDGET}, "
        f"boundary z < -{cs[BUDGET]:.2f}; {DRAWS} draws)\n"
    )
    print(f"{'change rounds':22s} {'shortcut blocks':>15s} {'gate blocks':>11s} {'runs used':>9s}")
    replay_rows = []
    for name in CHANGES:
        s, g, r = replay(base, ms.load(f"change-{name}"), masks, cs[BUDGET], rng)
        print(f"{name:22s} {s:15.2f} {g:11.2f} {r:9.1f}")
        replay_rows.append([name, "", "", s, g, r])
    for t, drop in PLANT:
        planted = plant(c00, types, t, drop, rng)
        real_drop = 100 * (c00[types == t].mean() - planted[types == t].mean())
        s, g, r = replay(base, planted, masks, cs[BUDGET], rng)
        name = "C00 + " + t + " -" + str(round(real_drop))
        print(f"{name:22s} {s:15.2f} {g:11.2f} {r:9.1f}")
        replay_rows.append([name, t, round(real_drop, 1), s, g, r])
    with open(OUT / "replay.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["change_rounds", "planted_type", "planted_drop", "shortcut_block", "gate5_block", "gate5_rounds"])
        w.writerows(replay_rows)

    print(
        f"\nPart B: smallest hidden drop in one task type (points) that the gate blocks "
        f"in >= {POWER:.0%} of experiments"
    )
    table = runs_needed(p_ref, types, scopes, masks, cs, rng)
    print(f"{'task type':20s} {'tasks':>5s} " + " ".join(f"{str(b) + ' runs':>8s}" for b in cs))
    for t in scopes[1:]:
        print(
            f"{t:20s} {int((types == t).sum()):5d} "
            + " ".join(f"{(str(table[t][b]) if table[t][b] is not None else '>50'):>8s}" for b in cs)
        )
    with open(OUT / "runs_needed_coarse.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task_type", "tasks"] + [f"min_drop_{b}_runs" for b in cs])
        for t in scopes[1:]:
            w.writerow([t, int((types == t).sum())] + [table[t][b] if table[t][b] is not None else "" for b in cs])


if __name__ == "__main__":
    main()
