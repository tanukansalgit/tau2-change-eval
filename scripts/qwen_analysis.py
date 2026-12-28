"""Same analysis pipeline as analysis.py / method_sim.py / robustness.py on qwen-* runs.

Reference: qwen-baseline + qwen-change-C00. Writes research/analysis/qwen/*.csv and summary.md.

Usage: uv run python research/scripts/qwen_analysis.py
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import method_sim as ms  # noqa: E402
import review_checks as rc  # noqa: E402
import robustness as rb  # noqa: E402

import analysis as an  # noqa: E402

OUT = Path("research/analysis/qwen")
CHANGES = ["C02", "C04", "C05", "C06", "C09", "C11", "C17", "C25"]
BOOT = 2000
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def write(rows, name):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def measured_world(chg, p_ref, types, cells, name):
    if cells.get((name, "overall"), "none") != "none":
        return chg.mean(axis=1)
    p = p_ref.copy()
    for t in set(types):
        if cells.get((name, t), "none") != "none":
            p[types == t] = chg.mean(axis=1)[types == t]
    return p


def runs_needed(p_ref, types, scopes, masks, cs, rng):
    rows = []
    for t in scopes[1:]:
        cells = []
        for b in (3, 5, 10):
            found = None
            for drop in range(5, 61):
                p = ms.planted_world(p_ref, types, t, drop)
                ref, chg = ms.simulate(p_ref, p, rng)
                if ms.gate(ref, chg, masks, cs[b], b)[0].mean() >= 0.8:
                    found = round(-100 * (p - p_ref)[types == t].mean())
                    break
            cells.append(found)
        rows.append(
            {
                "task_type": t,
                "tasks": int((types == t).sum()),
                **{f"min_drop_{b}_runs": c if c else "" for b, c in zip((3, 5, 10), cells, strict=True)},
            }
        )
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(21)
    types = ms.task_types()
    scopes, masks, margins = ms.scope_masks(types)
    scopes = list(scopes)
    base, c00 = ms.load("qwen-baseline"), ms.load("qwen-change-C00")
    ref = np.concatenate([base, c00], axis=1)
    p_ref = ref.mean(axis=1)
    changes = {c: ms.load(f"qwen-change-{c}") for c in CHANGES}

    totals = 100 * ref.mean(axis=0)
    say("# Qwen-3-32B agent: main analyses (seed 21)\n")
    say(
        f"Identical agent, 20 runs: totals {totals.min():.1f}-{totals.max():.1f} "
        f"(spread {totals.max() - totals.min():.1f}, SD {totals.std(ddof=1):.1f}); "
        f"mean p(1-p) {(p_ref * (1 - p_ref)).mean():.3f}; "
        f"mixed tasks {int(((ref.sum(1) > 0) & (ref.sum(1) < 20)).sum())} of {len(p_ref)}.\n"
    )

    null = an.true_effects(base, {"C00": c00}, types, rng)
    rows = an.true_effects(ref, changes, types, rng)
    write(rows + [dict(r, change="C00-null") for r in null], "true_effects.csv")
    cells = {(r["change"], r["scope"]): r["truth"] for r in rows}
    found = [f"{r['scope']} {r['effect']:+.1f}" for r in null if r["truth"] != "none"]
    say(f"## 1. True effects\n\nNull check (C00 vs baseline): {', '.join(found) or 'nothing significant'}.\n")
    say("| Change | Overall [95% CI] | q | Significant type effects |")
    say("|---|---|---|---|")
    for name, chg in changes.items():
        est, lo, hi = rc.boot_effects(ref, chg, scopes, masks, rng)
        q = next(r["q"] for r in rows if r["change"] == name and r["scope"] == "overall")
        sig = [
            f"{r['scope']} {r['effect']:+.1f}"
            for r in rows
            if r["change"] == name and r["scope"] != "overall" and r["truth"] != "none"
        ]
        say(f"| {name} | {est[0]:+.1f} [{lo[0]:+.1f}, {hi[0]:+.1f}] | {q:.3f} | {', '.join(sig) or 'none'} |")

    say("\n## 2. The shortcut (one reference run vs one change run; C00 vs baseline: 100 pairs, others: 200)\n")
    say("| Change | Truth | Wrong at θ = 2 [95% CI] | Wrong at θ = 5 [95% CI] |")
    say("|---|---|---|---|")
    sc = an.shortcut(ref, changes, cells)
    for name, chg in {"C00": c00, **changes}.items():
        truth = cells.get((name, "overall"), "none")
        r_ = base if name == "C00" else ref
        out = []
        for theta in (2.0, 5.0):
            point = rc.wrong_rate(r_, chg, truth, theta)
            bs = [
                rc.wrong_rate(
                    r_[:, rng.integers(r_.shape[1], size=r_.shape[1])],
                    chg[:, rng.integers(chg.shape[1], size=chg.shape[1])],
                    truth,
                    theta,
                )
                for _ in range(BOOT)
            ]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            out.append(f"{100 * point:.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]")
            if name == "C00":
                sc.append(
                    {
                        "change": "C00-null",
                        "theta": theta,
                        "truth_overall": "none",
                        "truly_hurt_types": "-",
                        "pairs": r_.shape[1] * chg.shape[1],
                        "said_hurt": "",
                        "said_none": "",
                        "said_help": "",
                        "wrong": round(point, 3),
                        "min_diff": "",
                        "max_diff": "",
                    }
                )
        say(f"| {name} | {truth} | {out[0]} | {out[1]} |")
    write(sc, "shortcut.csv")

    ms.SIMS = 4000
    cs = {b: ms.calibrate(p_ref, masks, b, rng) for b in ms.GATE_BUDGETS}
    worlds = [("identical", p_ref.copy())]
    worlds += [(f"measured-{n}", measured_world(changes[n], p_ref, types, cells, n)) for n in CHANGES]
    worlds += [(f"planted-{t}-{d}", ms.planted_world(p_ref, types, t, d)) for t, d in ms.PLANTED]
    sim = [ms.evaluate(name, p_ref, p, scopes, masks, margins, cs, rng) for name, p in worlds]
    write(sim, "method_sim.csv")
    say(
        "\n## 3. Gate on simulated worlds (boundary calibrated on Qwen's reference: "
        + ", ".join(f"B = {b}: C = {c:.2f}" for b, c in cs.items())
        + ")\n"
    )
    say("| World | Should block | Shortcut | Total, 10 runs | Gate 3 | Gate 5 | Gate 10 (runs used) |")
    say("|---|---|---|---|---|---|---|")
    for r in sim:
        say(
            f"| {r['world']} | {'yes' if r['should_block'] else 'no'} | {r['shortcut_block']:.2f} | "
            f"{r['fixed10_block']:.2f} | {r['gate3_block']:.2f} | {r['gate5_block']:.2f} | "
            f"{r['gate10_block']:.2f} ({r['gate10_rounds']:.1f}) |"
        )

    rb_rows = []
    for name, chg in {"C00": c00, **changes}.items():
        s, g, k = rb.replay(base, chg, masks, cs[rb.BUDGET], rng)
        rb_rows.append(
            {
                "change_rounds": name,
                "planted_type": "",
                "planted_drop": "",
                "shortcut_block": s,
                "gate5_block": g,
                "gate5_rounds": k,
            }
        )
    for t, drop in rb.PLANT:
        planted = rb.plant(c00, types, t, drop, rng)
        real = 100 * (c00[types == t].mean() - planted[types == t].mean())
        s, g, k = rb.replay(base, planted, masks, cs[rb.BUDGET], rng)
        rb_rows.append(
            {
                "change_rounds": f"C00 + {t} -{round(real)}",
                "planted_type": t,
                "planted_drop": round(real, 1),
                "shortcut_block": s,
                "gate5_block": g,
                "gate5_rounds": k,
            }
        )
    write(rb_rows, "replay.csv")
    say(f"\n## 4. Replay on the real Qwen rounds (gate budget {rb.BUDGET})\n")
    say("| Change rounds | Shortcut blocks | Gate blocks | Runs used |")
    say("|---|---|---|---|")
    for r in rb_rows:
        say(f"| {r['change_rounds']} | {r['shortcut_block']:.2f} | {r['gate5_block']:.2f} | {r['gate5_rounds']:.1f} |")

    ms.SIMS = 2000
    need = runs_needed(p_ref, types, scopes, masks, cs, rng)
    write(need, "runs_needed.csv")
    say("\n## 5. Runs needed (smallest planted drop blocked in >= 80%; 2,000 sims each)\n")
    say("| Task type | Tasks | 3 runs | 5 runs | 10 runs |")
    say("|---|---|---|---|---|")
    for r in need:
        say(
            f"| {r['task_type']} | {r['tasks']} | "
            + " | ".join(str(r[f"min_drop_{b}_runs"]) or ">60" for b in (3, 5, 10))
            + " |"
        )

    gpt = {(r["change"], r["scope"]): r for r in csv.DictReader(open("research/analysis/true_effects.csv"))}
    cross = []
    for name in CHANGES:
        g = gpt[(name, "overall")]
        q = next(r for r in rows if r["change"] == name and r["scope"] == "overall")
        cross.append(
            {
                "change": name,
                "gpt41mini_effect": g["effect"],
                "gpt41mini_truth": g["truth"],
                "qwen_effect": q["effect"],
                "qwen_truth": q["truth"],
            }
        )
    write(cross, "cross_model.csv")
    say("\n## 6. Same change, two agent models (overall effect, points)\n")
    say("| Change | gpt-4.1-mini | Qwen-3-32B |")
    say("|---|---|---|")
    for r in cross:
        say(
            f"| {r['change']} | {float(r['gpt41mini_effect']):+.1f} ({r['gpt41mini_truth']}) | "
            f"{r['qwen_effect']:+.1f} ({r['qwen_truth']}) |"
        )
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
