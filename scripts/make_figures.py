"""Paper figures, drawn only from saved results.

Fig 1: per-round pass rate of the unchanged agent (baseline and C00), with the widest single-run swing.
Fig 2: how often the shortcut (one run before, one after) gives the wrong verdict, per change.
Fig 3: block rates for hidden regressions in one task type (total unchanged), and for the identical agent.
Fig 4: smallest hidden drop the gate catches (80% of the time) vs tasks in the type.

Usage: uv run --with matplotlib python research/scripts/make_figures.py
Writes research/paper/figures/fig{1..4}.pdf and .png.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUNS = Path("research/runs")
ANALYSIS = Path("research/analysis")
OUT = Path("research/paper/figures")
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})


def rows(path):
    return list(csv.DictReader(open(path)))


def save(fig, name):
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches="tight")
    plt.close(fig)


def fig1():
    runs = {"Baseline": "step2-baseline", "Same agent,\nrerun later": "change-C00"}
    fig, ax = plt.subplots(figsize=(4.2, 2.4))
    allv = []
    for i, (label, run) in enumerate(runs.items()):
        v = [100 * float(r["pass_rate"]) for r in rows(RUNS / run / "rounds_summary.csv")]
        allv += v
        # Runs with the same score are stacked so every run stays visible.
        seen = {}
        ys = []
        for x in v:
            k = seen.get(x, 0)
            seen[x] = k + 1
            ys.append(i + 0.13 * (k - (v.count(x) - 1) / 2))
        ax.scatter(v, ys, s=28, label=label)
        ax.plot([sum(v) / len(v)] * 2, [i - 0.25, i + 0.25], color="black", lw=1)
    lo, hi = min(allv), max(allv)
    ax.annotate("", xy=(hi, -0.6), xytext=(lo, -0.6), arrowprops={"arrowstyle": "<->", "lw": 0.8})
    ax.text((lo + hi) / 2, -0.85, f"{hi - lo:.1f} points between single runs", ha="center", va="top")
    ax.set_yticks(range(len(runs)), list(runs))
    ax.set_ylim(-1.2, len(runs) - 0.4)
    ax.set_xlabel("Pass rate of one run over 114 tasks (%)")
    ax.set_title("The same agent, run 20 times", loc="left")
    save(fig, "fig1_same_agent_spread")


def fig2():
    data = rows(ANALYSIS / "shortcut.csv")
    order = {"none": 0, "help": 1, "hurt": 2}
    changes = sorted(
        {r["change"] for r in data},
        key=lambda c: (order[next(r["truth_overall"] for r in data if r["change"] == c)], c),
    )
    wrong = {(r["change"], float(r["theta"])): 100 * float(r["wrong"]) for r in data}
    truth = {r["change"]: r["truth_overall"] for r in data}
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    x = range(len(changes))
    for theta, off in [(2.0, -0.2), (5.0, 0.2)]:
        ax.bar(
            [i + off for i in x], [wrong[(c, theta)] for c in changes], width=0.4, label=f"threshold {theta:g} points"
        )
    for i, c in enumerate(changes):
        if max(wrong[(c, 2.0)], wrong[(c, 5.0)]) < 1:
            ax.text(i, 1, "0", ha="center", va="bottom", fontsize=7)
    for i in range(1, len(changes)):
        if truth[changes[i]] != truth[changes[i - 1]]:
            ax.axvline(i - 0.5, color="grey", lw=0.6, ls=":")
    ax.set_xticks(list(x), [f"{c}\n{truth[c]}" for c in changes])
    ax.set_ylabel("Wrong verdicts (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Shortcut verdict errors, by change and its true effect", loc="left")
    ax.legend(frameon=False, loc="upper right")
    save(fig, "fig2_shortcut_errors")


def fig3():
    data = {r["world"]: r for r in rows(ANALYSIS / "method_sim.csv")}
    worlds = [
        ("identical", "Identical\nagent"),
        ("planted-multi-10", "multi\n−9.5"),
        ("planted-multi-20", "multi\n−18.5"),
        ("planted-exchange-10", "exchange\n−9.0"),
        ("planted-exchange-20", "exchange\n−16.9"),
        ("planted-cancel-10", "cancel\n−10"),
        ("planted-cancel-20", "cancel\n−20"),
    ]
    methods = [
        ("shortcut_block", "Shortcut (1 run each)"),
        ("fixed10_block", "Totals, 10 runs"),
        ("gate5_block", "Per-type gate, ≤5 runs"),
        ("gate10_block", "Per-type gate, ≤10 runs"),
    ]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    w = 0.8 / len(methods)
    for k, (col, label) in enumerate(methods):
        ax.bar(
            [i + (k - 1.5) * w for i in range(len(worlds))],
            [100 * float(data[wk][col]) for wk, _ in worlds],
            width=w,
            label=label,
        )
    ax.axvline(0.5, color="grey", lw=0.6, ls=":")
    ax.set_xticks(range(len(worlds)), [lbl for _, lbl in worlds])
    ax.set_ylabel("Changes blocked (%)")
    ax.set_ylim(0, 105)
    ax.text(0, 102, "should not block", ha="center", fontsize=7)
    ax.text(3.5, 102, "should block (hidden drop in one type; total unchanged)", ha="center", fontsize=7)
    ax.legend(frameon=False, fontsize=7, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    ax.set_title("Catching regressions confined to one task type (simulation)", loc="left")
    save(fig, "fig3_hidden_regressions")


def fig4():
    data = rows(ANALYSIS / "runs_needed_fine.csv")
    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    for col, label in [("min_drop_3_runs", "3 runs"), ("min_drop_5_runs", "5 runs"), ("min_drop_10_runs", "10 runs")]:
        pts = [(int(r["tasks"]), int(r[col])) for r in data if r[col]]
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=22, label=label)
    names = {}
    for r in data:
        names.setdefault(int(r["tasks"]), []).append(r["task_type"])
    for n, ts in names.items():
        y = min(int(r["min_drop_10_runs"]) for r in data if int(r["tasks"]) == n)
        ax.annotate(
            "\n".join(ts), (n, y), fontsize=6, xytext=(0, -6), textcoords="offset points", ha="center", va="top"
        )
    ax.set_ylim(8, 42)
    ax.set_xlabel("Tasks in the type")
    ax.set_ylabel("Smallest drop caught\n80% of the time (points)")
    ax.set_title("Detection limit is set by tasks per type", loc="left")
    ax.legend(frameon=False, title="gate budget", fontsize=7, title_fontsize=7)
    save(fig, "fig4_detection_limit")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    fig3()
    fig4()
    print(f"wrote 4 figures to {OUT}")


if __name__ == "__main__":
    main()
