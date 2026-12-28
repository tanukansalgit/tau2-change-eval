"""Test one change with the per-type gate. Edit the four marked lines to use your own benchmark.

As written, it tests change C24 (a switch to gpt-5.4-mini) against the saved baseline.
Your results must be arrays of 1 (pass) or 0 (fail), one row per task and one column per run, with
exactly 10 runs of the unchanged agent (REF_ROUNDS in method_sim.py). The gate assumes conversations
are independent; if your tasks share state, check that first.

Usage: uv run --no-project --python 3.12 --with-requirements research/requirements.txt \
         python research/scripts/gate_example.py
"""

import method_sim as ms
import numpy as np


def main():
    ref = ms.load("step2-baseline")  # EDIT: tasks x 10 runs of the unchanged agent
    chg = ms.load("change-C24")  # EDIT: tasks x runs of the changed agent
    types = ms.task_types()  # EDIT: one type label per task
    budget = 5  # EDIT: the most runs you will do of a change (at most the runs in chg)

    ms.check_runs(ref, chg, types)
    scopes, masks, _ = ms.scope_masks(types)
    # The boundary depends on the benchmark, so it is recalibrated from your reference runs.
    boundary = ms.calibrate(ref.mean(axis=1), masks, budget, np.random.default_rng(0))

    for k in range(1, budget + 1):
        effect, se = ms.stats(ref.sum(axis=1), chg[:, :k].sum(axis=1), k, masks)
        worse = [f"{s} ({e:+.1f} points)" for s, e, z in zip(scopes, effect, effect / se, strict=True) if z < -boundary]
        if worse:
            print(f"BLOCK after run {k}: {', '.join(worse)}")
            return
    print(f"SHIP: nothing clearly worse after {budget} runs")


if __name__ == "__main__":
    main()
