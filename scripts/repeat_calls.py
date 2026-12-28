"""How often the agent calls exchange or modify more than once on the same order.

Reads the full conversations (runs/<condition>/round-*.json, in the data archive), so it is not part of
reproduce.sh, which uses only the per-task pass counts.

Usage: uv run python research/scripts/repeat_calls.py
"""

import collections
import glob
import json
import sys

RUNS = "research/runs"
TOOLS = {"exchange_delivered_order_items", "modify_pending_order_items"}
CONDITIONS = ["step2-baseline", "change-C06", "qwen-baseline", "qwen-change-C06"]


def repeat_rate(condition):
    used = repeated = 0
    for path in sorted(glob.glob(f"{RUNS}/{condition}/round-*.json")):
        data = json.load(open(path))
        sims = data["simulations"] if isinstance(data, dict) else data
        for sim in sims:
            calls = collections.Counter()
            for msg in sim.get("messages", []):
                for call in msg.get("tool_calls") or []:
                    if call.get("name") in TOOLS:
                        calls[(call["name"], str(call.get("arguments", {}).get("order_id")))] += 1
            if calls:
                used += 1
                repeated += any(n > 1 for n in calls.values())
    return used, repeated


if __name__ == "__main__":
    print("| Condition | Conversations using exchange/modify | With a repeated call on the same order |")
    print("|---|---|---|")
    for condition in CONDITIONS:
        used, repeated = repeat_rate(condition)
        if not used:
            sys.exit(f"No conversations in {RUNS}/{condition}/. Download them first (see README).")
        print(f"| {condition} | {used} | {repeated} ({100 * repeated / used:.1f}%) |")
