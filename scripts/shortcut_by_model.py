"""Single-run shortcut error on do-nothing changes, under each agent model's own per-task pass rates.

Usage:  uv run python research/scripts/shortcut_by_model.py

For each agent model we ran, both the "before" and the "after" run are drawn from that
model's per-task pass rates, so any difference is noise. Reports how often one run
before and one after differ by at least 2 and 5 points. Writes
research/analysis/shortcut_by_model.csv.
"""

import csv
from pathlib import Path

import numpy as np

RUNS = Path("research/runs")
OUT = Path("research/analysis")
SIMS = 200_000
THRESHOLDS = (2.0, 5.0)
MODELS = {
    "gpt-4.1-mini": ["step2-baseline", "change-C00"],
    "gpt-4.1": ["change-C14"],
    "gpt-4.1-nano": ["change-C15"],
    "gpt-5.4-mini": ["change-C24"],
    "qwen-3-32b": ["qwen-baseline", "qwen-change-C00"],
}


def outcomes(run):
    rows = sorted(csv.DictReader(open(RUNS / run / "per_task.csv")), key=lambda r: int(r["task_id"]))
    return np.array([[int(r[f"round_{i}"]) for i in range(1, 11)] for r in rows])


def main():
    rng = np.random.default_rng(5)
    rows = []
    for model, runs in MODELS.items():
        p = np.hstack([outcomes(r) for r in runs]).mean(axis=1)
        before = (rng.random((SIMS, len(p))) < p).mean(axis=1) * 100
        after = (rng.random((SIMS, len(p))) < p).mean(axis=1) * 100
        diff = np.abs(after - before)
        row = {
            "model": model,
            "runs": 10 * len(runs),
            "pass_rate": round(float(100 * p.mean()), 1),
            "mean_pq": round(float((p * (1 - p)).mean()), 3),
        }
        for t in THRESHOLDS:
            row[f"wrong_at_{t:g}"] = round(float((diff >= t).mean()), 3)
        rows.append(row)
        print(row)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "shortcut_by_model.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
