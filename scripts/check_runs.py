"""Sanity-check run/ CSVs, then run reproduce.sh.

Usage (τ-bench root, this repo as research/):
  uv run --no-project --python 3.12 --with-requirements research/requirements.txt \
    python research/scripts/check_runs.py
"""

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path("research")
RUNS = ROOT / "runs"


def main():
    errors = []
    dirs = sorted(p for p in RUNS.iterdir() if p.is_dir() and (p / "per_task.csv").exists())
    n_base = sum(d.name == "step2-baseline" for d in dirs)
    n_chg = sum(d.name.startswith("change-") for d in dirs)
    n_qwen = sum(d.name.startswith("qwen-") for d in dirs)
    if (n_base, n_chg, n_qwen) != (1, 14, 10):
        errors.append(f"expected 1 step2-baseline, 14 change-*, 10 qwen-*; got {n_base}, {n_chg}, {n_qwen}")

    for d in dirs:
        rows = list(csv.DictReader(open(d / "per_task.csv")))
        if len(rows) != 114:
            errors.append(f"{d.name}: {len(rows)} tasks in per_task.csv, want 114")
            continue
        pass_sum = sum(int(r["passes"]) for r in rows)
        rounds = list(csv.DictReader(open(d / "rounds_summary.csv")))
        if len(rounds) != 10:
            errors.append(f"{d.name}: {len(rounds)} rounds in rounds_summary.csv, want 10")
        want = sum(int(r["passes"]) for r in rounds)
        if pass_sum != want:
            errors.append(f"{d.name}: passes {pass_sum} in per_task vs {want} in rounds_summary")

    if errors:
        print(f"{len(errors)} check(s) failed:", file=sys.stderr)
        for e in errors:
            print(" ", e, file=sys.stderr)
        sys.exit(1)

    print(f"run CSVs OK ({len(dirs)} conditions)")
    sys.exit(subprocess.run(["bash", str(ROOT / "reproduce.sh")], cwd=Path.cwd()).returncode)


if __name__ == "__main__":
    main()
