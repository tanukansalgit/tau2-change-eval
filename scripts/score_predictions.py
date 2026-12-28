"""Score the pre-registered predictions against the true effects in true_effects.csv.

Predictions are transcribed from the "recorded before running" lines in research/runs/change-CXX.md
(same as research/changes/CHANGES.md). Overall: right if the true verdict is in the predicted set
("none to small drop" allows none or hurt). Type-level: each named type prediction is right only if
that type's true verdict has the predicted direction.

Usage: uv run python research/scripts/score_predictions.py
"""

import csv
from pathlib import Path

OVERALL = {
    "C02": {"none"},
    "C04": {"none", "hurt"},
    "C05": {"hurt"},
    "C06": {"hurt"},
    "C09": {"none"},
    "C11": {"hurt"},
    "C14": {"help"},
    "C15": {"hurt"},
    "C16": {"none", "help"},
    "C17": {"none"},
    "C20": {"hurt"},
    "C24": {"help"},
    "C25": {"help"},
}
TYPES = {
    "C04": [("no_action", "hurt")],
    "C05": [("no_action", "hurt")],
    "C06": [("exchange", "hurt"), ("modify_items", "hurt"), ("multi", "hurt")],
    "C11": [("exchange", "hurt"), ("modify_items", "hurt"), ("multi", "hurt")],
    "C16": [("exchange", "help"), ("modify_items", "help")],
    "C17": [("no_action", "help"), ("cancel", "hurt"), ("return", "hurt"), ("address_or_payment", "hurt")],
    "C20": [("multi", "hurt")],
    "C25": [("exchange", "help")],
}


def main():
    truth = {
        (r["change"], r["scope"]): r["truth"] for r in csv.DictReader(open(Path("research/analysis/true_effects.csv")))
    }
    right = opposite = 0
    for c, ok in OVERALL.items():
        t = truth[(c, "overall")]
        verdict = "right" if t in ok else "wrong"
        if verdict == "wrong" and t != "none" and ({"help", "hurt"} - {t}) & ok:
            verdict = "opposite"
            opposite += 1
        right += verdict == "right"
        print(f"{c} overall: predicted {'/'.join(sorted(ok)):10s} true {t:5s} -> {verdict}")
    print(f"\noverall: {right}/{len(OVERALL)} right, {opposite} opposite direction")
    hits = total = 0
    for c, preds in TYPES.items():
        for scope, d in preds:
            t = truth[(c, scope)]
            total += 1
            hits += t == d
            print(f"{c} {scope:20s} predicted {d:4s} true {t}")
    print(f"\ntype-level: {hits}/{total} predicted type effects confirmed")


if __name__ == "__main__":
    main()
