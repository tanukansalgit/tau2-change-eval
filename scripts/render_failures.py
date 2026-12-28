"""Sample failed baseline conversations and render each as a readable page for the fault audit.

Samples N failures uniformly at random (seeded) from the baseline run, so the label shares
estimate the shares among all baseline failures. Writes
research/analysis/fault_audit/conv_NN.md and sample.csv.

Usage: uv run python research/scripts/render_failures.py
"""

import csv
import json
import random
from pathlib import Path

RUN = "data/simulations/step2-baseline/results.json"
OUT = Path("research/analysis/fault_audit")
N = 50
SEED = 7
TOOL_RESULT_CHARS = 20000


def fmt_args(args):
    return json.dumps(args, ensure_ascii=False)


def render(sim, task, task_type):
    scen = task["user_scenario"]["instructions"]
    ev = task["evaluation_criteria"]
    ri = sim["reward_info"]
    lines = [f"# Task {sim['task_id']} (type: {task_type}), round {sim['trial'] + 1}", ""]
    lines += ["## Customer role card (from the dataset)", ""]
    for k in ("reason_for_call", "known_info", "unknown_info", "task_instructions"):
        if scen.get(k) and scen[k].strip() not in ("", "."):
            lines.append(f"- **{k}:** {scen[k]}")
    lines += ["", "## Answer key (actions a correct agent takes)", ""]
    for a in ev.get("actions") or []:
        lines.append(f"- `{a['name']}` {fmt_args(a['arguments'])}")
    for a in ev.get("nl_assertions") or []:
        lines.append(f"- Must communicate: {a}")
    lines += [
        "",
        "## Why the grader failed it",
        "",
        f"- Breakdown: {ri.get('reward_breakdown')}",
        f"- Database matches the answer key's end state: {ri['db_check']['db_match']}",
    ]
    for c in ri.get("action_checks") or []:
        if not c["action_match"]:
            lines.append(f"- Expected action not matched: `{c['action']['name']}` {fmt_args(c['action']['arguments'])}")
    for n in ri.get("nl_assertions") or []:
        lines.append(f'- Assertion "{n["nl_assertion"]}" met={n["met"]}: {n["justification"]}')
    lines += [f"- Termination: {sim['termination_reason']}", "", "## Conversation", ""]
    for m in sim["messages"]:
        role = m["role"]
        if role == "tool":
            content = str(m.get("content", ""))
            if len(content) > TOOL_RESULT_CHARS:
                content = content[:TOOL_RESULT_CHARS] + " …[truncated]"
            lines.append(f"> TOOL RESULT{' (error)' if m.get('error') else ''}: {content}")
        else:
            who = "AGENT" if role == "assistant" else "CUSTOMER"
            if m.get("content"):
                lines.append(f"**{who}:** {m['content']}")
            for tc in m.get("tool_calls") or []:
                lines.append(f"**{who} calls** `{tc['name']}` {fmt_args(tc['arguments'])}")
        lines.append("")
    return "\n".join(lines)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.load(open(RUN))
    tasks = {t["id"]: t for t in data["tasks"]}
    types = {r["task_id"]: r["task_type"] for r in csv.DictReader(open("research/task_types.csv"))}
    failures = [s for s in data["simulations"] if (s.get("reward_info") or {}).get("reward") == 0]
    failures.sort(key=lambda s: (int(s["task_id"]), s["trial"]))
    sample = random.Random(SEED).sample(failures, N)
    sample.sort(key=lambda s: (int(s["task_id"]), s["trial"]))
    rows = []
    for i, sim in enumerate(sample, 1):
        name = f"conv_{i:02d}.md"
        (OUT / name).write_text(render(sim, tasks[sim["task_id"]], types[sim["task_id"]]))
        rows.append(
            {
                "file": name,
                "task_id": sim["task_id"],
                "round": sim["trial"] + 1,
                "task_type": types[sim["task_id"]],
                "breakdown": json.dumps(sim["reward_info"].get("reward_breakdown")),
            }
        )
    with open(OUT / "sample.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(failures)} baseline failures; sampled {N} (seed {SEED}) into {OUT}")


if __name__ == "__main__":
    main()
