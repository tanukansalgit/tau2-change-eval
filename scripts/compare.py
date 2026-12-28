"""Compare a change run with the baseline (and the C00 repeat), overall and per task type.

Usage: uv run python research/scripts/compare.py change-C02
"""

import csv
import random
import sys
from pathlib import Path

RUNS = Path("research/runs")


def load(run):
    rows = csv.DictReader(open(RUNS / run / "per_task.csv"))
    return {r["task_id"]: (int(r["passes"]), int(r["runs"])) for r in rows}


def rate(d, ids):
    return sum(d[i][0] for i in ids) / sum(d[i][1] for i in ids)


def sign_flip_p(diffs, n=20000):
    obs = abs(sum(diffs))
    rng = random.Random(0)
    hits = sum(abs(sum(x * rng.choice((1, -1)) for x in diffs)) >= obs for _ in range(n))
    return hits / n


def main(run):
    base, c00, chg = load("step2-baseline"), load("change-C00"), load(run)
    types = {r["task_id"]: r["task_type"] for r in csv.DictReader(open("research/task_types.csv"))}
    ids = sorted(chg, key=int)
    print(
        f"overall  base={rate(base, ids):.3f}  c00={rate(c00, ids):.3f}  {run}={rate(chg, ids):.3f}"
        f"  diff_vs_base={100 * (rate(chg, ids) - rate(base, ids)):+.1f}"
    )
    print(f"{'type':20s} {'n':>3s} {'base':>5s} {'c00':>5s} {'chg':>5s} {'vs_base':>8s} {'c00_noise':>9s}")
    for t in sorted(set(types.values())):
        tid = [i for i in ids if types[i] == t]
        b, z, c = rate(base, tid), rate(c00, tid), rate(chg, tid)
        print(f"{t:20s} {len(tid):3d} {b:5.2f} {z:5.2f} {c:5.2f} {100 * (c - b):+8.1f} {100 * (z - b):+9.1f}")
    diffs = [chg[i][0] - base[i][0] for i in ids]
    print(
        f"tasks same={sum(d == 0 for d in diffs)}  |diff|>=3: {sum(abs(d) >= 3 for d in diffs)}"
        f"  |diff|>=5: {sum(abs(d) >= 5 for d in diffs)}  sign-flip p={sign_flip_p(diffs):.3f}"
    )
    print(
        f"always pass base={sum(base[i][0] == 10 for i in ids)} chg={sum(chg[i][0] == 10 for i in ids)}"
        f"  always fail base={sum(base[i][0] == 0 for i in ids)} chg={sum(chg[i][0] == 0 for i in ids)}"
    )


if __name__ == "__main__":
    main(sys.argv[1])
