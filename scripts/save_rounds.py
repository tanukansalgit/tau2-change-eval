"""Split a tau2 results.json into one file per round, plus a per-task results table.

Usage:  uv run python research/scripts/save_rounds.py step2-baseline

Writes to research/runs/<run-name>/:
  round-01.json, round-02.json, ...   every conversation of that round (full detail)
  per_task.csv                        one row per task, one pass/fail column per round
  rounds_summary.csv                  one row per round: conversations, scored, passes, pass rate
Re-running overwrites these files with the latest results.

Conversations without a score (e.g. infrastructure errors such as an expired
token) are kept in round-NN.json but left out of passes and pass rates.
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main(run_name: str) -> None:
    results = json.loads((ROOT / "data/simulations" / run_name / "results.json").read_text())
    out_dir = ROOT / "research/runs" / run_name
    out_dir.mkdir(parents=True, exist_ok=True)

    by_round = defaultdict(list)
    for sim in results["simulations"]:
        by_round[sim["trial"]].append(sim)

    rewards = defaultdict(dict)
    summary_rows = []
    for trial in sorted(by_round):
        sims = sorted(by_round[trial], key=lambda s: int(s["task_id"]))
        round_no = trial + 1
        (out_dir / f"round-{round_no:02d}.json").write_text(
            json.dumps({"run": run_name, "round": round_no, "info": results["info"], "simulations": sims}, indent=2)
        )
        passes = scored = 0
        for sim in sims:
            reward = (sim.get("reward_info") or {}).get("reward")
            if reward is None:
                continue
            rewards[sim["task_id"]][round_no] = reward
            scored += 1
            passes += reward == 1.0
        summary_rows.append([round_no, len(sims), scored, passes, round(passes / scored, 4) if scored else ""])

    rounds = sorted({r for task in rewards.values() for r in task})
    with open(out_dir / "per_task.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["task_id", *[f"round_{r}" for r in rounds], "passes", "runs"])
        for task_id in sorted(rewards, key=int):
            row = [rewards[task_id].get(r) for r in rounds]
            done = [x for x in row if x is not None]
            writer.writerow([task_id, *("" if x is None else int(x) for x in row), int(sum(done)), len(done)])

    with open(out_dir / "rounds_summary.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["round", "conversations", "scored", "passes", "pass_rate"])
        writer.writerows(summary_rows)

    for round_no, total, scored, passes, rate in summary_rows:
        unscored = f", {total - scored} UNSCORED" if scored < total else ""
        rate_text = f"{rate:.1%}" if scored else "n/a"
        print(f"round {round_no}: {total} conversations{unscored}, {passes}/{scored} passed ({rate_text})")
    print(f"saved to {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1])
