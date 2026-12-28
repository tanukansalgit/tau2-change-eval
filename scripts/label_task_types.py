"""Assign each retail task one task type from its answer-key write actions.

Usage:  uv run python research/scripts/label_task_types.py

The type describes what a correct agent must do, not what the customer asks
for: a customer may ask for something the policy forbids (e.g. undoing a
cancellation), and the answer key then has no write action.

Rule:
  1. Map each write action in the answer key to an operation:
       cancel_pending_order                         -> cancel
       return_delivered_order_items                 -> return
       exchange_delivered_order_items               -> exchange
       modify_pending_order_items                   -> modify_items
       modify_pending_order_address, modify_user_address,
       modify_pending_order_payment                 -> address_or_payment
     transfer_to_human_agents and read-only tools are not operations.
  2. No operation               -> no_action (lookup only, refusal, or handoff)
     Exactly one operation      -> that operation
     Two or more operations     -> multi

Writes research/task_types.csv (task_id, task_type, split, operations).
"""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RETAIL = ROOT / "data/tau2/domains/retail"

OPERATION = {
    "cancel_pending_order": "cancel",
    "return_delivered_order_items": "return",
    "exchange_delivered_order_items": "exchange",
    "modify_pending_order_items": "modify_items",
    "modify_pending_order_address": "address_or_payment",
    "modify_user_address": "address_or_payment",
    "modify_pending_order_payment": "address_or_payment",
}


def task_type(task: dict) -> tuple[str, list[str]]:
    actions = (task.get("evaluation_criteria") or {}).get("actions") or []
    operations = sorted({OPERATION[a["name"]] for a in actions if a["name"] in OPERATION})
    if not operations:
        return "no_action", operations
    if len(operations) == 1:
        return operations[0], operations
    return "multi", operations


def main() -> None:
    tasks = json.loads((RETAIL / "tasks.json").read_text())
    splits = json.loads((RETAIL / "split_tasks.json").read_text())
    split_of = {tid: name for name in ("train", "test") for tid in splits[name]}

    rows = []
    for task in sorted(tasks, key=lambda t: int(t["id"])):
        label, operations = task_type(task)
        rows.append([task["id"], label, split_of.get(task["id"], ""), "+".join(operations)])

    out = ROOT / "research/task_types.csv"
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["task_id", "task_type", "split", "operations"])
        writer.writerows(rows)

    counts = Counter(r[1] for r in rows)
    train = Counter(r[1] for r in rows if r[2] == "train")
    test = Counter(r[1] for r in rows if r[2] == "test")
    print(f"{'task_type':20s} {'all':>4s} {'train':>6s} {'test':>5s}")
    for label, n in counts.most_common():
        print(f"{label:20s} {n:4d} {train[label]:6d} {test[label]:5d}")
    print(f"{'total':20s} {len(rows):4d} {sum(train.values()):6d} {sum(test.values()):5d}")
    print(f"saved to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
