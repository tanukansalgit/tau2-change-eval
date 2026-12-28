"""Extra checks on the main results: intervals, predictions, and robustness of the gate.

A. Bootstrap 95% intervals for every change's estimated effect (overall and per type),
   resampling runs within each condition (20 reference, 10 change).
B. Bootstrap 95% intervals for the shortcut's wrong-verdict rates (the 200 pairs reuse runs,
   so the rate is resampled at the run level, not the pair level).
C. The 16 type-level predictions: direction of the point estimate, and whether any is
   significantly in the opposite direction.
D. Gate false-block rate on null worlds with other per-task base rates (C is calibrated on the
   reference rates only).
E. Gate detection under other ways of building a hidden regression.
F. Runs-needed table on a 1-point grid with Monte Carlo uncertainty.

Usage: uv run python research/scripts/review_checks.py
Writes research/analysis/review_checks.md.
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import method_sim as ms  # noqa: E402

OUT = Path("research/analysis")
BOOT = 2000
CHANGES = ["C02", "C04", "C05", "C06", "C09", "C11", "C14", "C15", "C16", "C17", "C20", "C24", "C25"]
PRED_TYPES = {
    "C04": {"no_action": -1},
    "C05": {"no_action": -1},
    "C06": {"exchange": -1, "modify_items": -1, "multi": -1},
    "C11": {"exchange": -1, "modify_items": -1, "multi": -1},
    "C16": {"exchange": 1, "modify_items": 1},
    "C17": {"no_action": 1, "cancel": -1, "return": -1, "address_or_payment": -1},
    "C20": {"multi": -1},
    "C25": {"exchange": 1},
}
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def scope_effect(chg, ref, mask):
    return 100 * (chg[mask].mean() - ref[mask].mean())


def boot_effects(ref, chg, scopes, masks, rng):
    est = np.array([scope_effect(chg, ref, m) for m in masks])
    draws = np.empty((BOOT, len(masks)))
    for b in range(BOOT):
        r = ref[:, rng.integers(ref.shape[1], size=ref.shape[1])]
        c = chg[:, rng.integers(chg.shape[1], size=chg.shape[1])]
        draws[b] = [scope_effect(c, r, m) for m in masks]
    lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
    return est, lo, hi


def wrong_rate(ref, chg, truth, theta):
    d = 100 * (chg.mean(axis=0)[None, :] - ref.mean(axis=0)[:, None])
    said = np.where(d <= -theta, "hurt", np.where(d >= theta, "help", "none"))
    return (said != truth).mean()


def part_a_b_c(ref, types, scopes, masks, truth, rng):
    say("## A. Estimated effects with bootstrap 95% intervals (points)\n")
    say("| Change | Overall | Significant type effects (q < 0.05) |")
    say("|---|---|---|")
    effects = {}
    for name in CHANGES:
        chg = ms.load(f"change-{name}")
        est, lo, hi = boot_effects(ref, chg, scopes, masks, rng)
        effects[name] = (est, lo, hi)
        sig = [
            f"{s} {est[i]:+.1f} [{lo[i]:+.1f}, {hi[i]:+.1f}]"
            for i, s in enumerate(scopes)
            if i and truth.get((name, s), "none") != "none"
        ]
        say(f"| {name} | {est[0]:+.1f} [{lo[0]:+.1f}, {hi[0]:+.1f}] | {'; '.join(sig) or 'none'} |")

    say("\n## B. Shortcut wrong-verdict rate with run-level bootstrap 95% intervals\n")
    say("| Change | Truth | θ = 2 | θ = 5 |")
    say("|---|---|---|---|")
    for name in CHANGES:
        chg = ms.load(f"change-{name}")
        t = truth.get((name, "overall"), "none")
        cells = []
        for theta in (2.0, 5.0):
            point = wrong_rate(ref, chg, t, theta)
            bs = [
                wrong_rate(ref[:, rng.integers(20, size=20)], chg[:, rng.integers(10, size=10)], t, theta)
                for _ in range(BOOT)
            ]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            cells.append(f"{100 * point:.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]")
        say(f"| {name} | {t} | {cells[0]} | {cells[1]} |")

    say("\n## C. Type-level predictions\n")
    say("| Change | Type | Predicted | Estimate [95% CI] | Same direction? | CI excludes 0 |")
    say("|---|---|---|---|---|---|")
    same = contra = excl = 0
    for name, preds in PRED_TYPES.items():
        est, lo, hi = effects[name]
        for t, sign in preds.items():
            i = scopes.index(t)
            agrees = np.sign(est[i]) == sign
            same += bool(agrees)
            ex = lo[i] > 0 or hi[i] < 0
            excl += ex
            contra += ex and not agrees
            say(
                f"| {name} | {t} | {'up' if sign > 0 else 'down'} | {est[i]:+.1f} [{lo[i]:+.1f}, {hi[i]:+.1f}] | "
                f"{'yes' if agrees else 'no'} | {'yes' if ex else 'no'} |"
            )
    say(
        f"\nPoint estimate in the predicted direction: {same} of 16. Bootstrap CI excludes 0: {excl} of 16 "
        f"(of which opposite to the prediction: {contra}). None is significant after BH correction (Table 2)."
    )


def part_d(p_ref, masks, cs, rng):
    say("\n## D. Gate false-block rate on other null worlds (C calibrated on the reference only)\n")
    say("| Null world (same rates for reference and change) | Gate 3 | Gate 5 | Gate 10 |")
    say("|---|---|---|---|")
    worlds = {"reference rates (calibration world)": p_ref}
    for name in ("C14", "C24", "C15"):
        worlds[f"{name} per-task rates"] = ms.load(f"change-{name}").mean(axis=1)
    worlds["reference rates pulled halfway to 0.5"] = 0.5 * p_ref + 0.25
    worlds["reference rates, tasks shuffled across types"] = rng.permutation(p_ref)
    for label, p in worlds.items():
        ref, chg = ms.simulate(p, p, rng)
        row = [ms.gate(ref, chg, masks, cs[b], b)[0].mean() for b in (3, 5, 10)]
        say(f"| {label} | " + " | ".join(f"{x:.3f}" for x in row) + " |")


def concentrated_world(p_ref, types, target, drop, other=None):
    """Drop the target type by `drop` points by zeroing its most reliable tasks; rebalance in `other` (or all)."""
    p = p_ref.copy()
    idx = np.flatnonzero(types == target)
    need = drop / 100 * len(idx)
    for i in idx[np.argsort(-p[idx])]:
        take = min(p[i], need)
        p[i] -= take
        need -= take
        if need <= 1e-9:
            break
    lost = (p_ref - p).sum()
    rest = (types == other) if other else (types != target)
    for _ in range(50):
        room = np.where(rest, 1 - p, 0)
        if lost <= 1e-9 or room.sum() <= 0:
            break
        add = np.minimum(room, lost * room / room.sum())
        p += add
        lost -= add.sum()
    return p


def part_e(p_ref, types, masks, cs, rng):
    say("\n## E. Gate detection for other constructions of a hidden 20-point regression\n")
    say("| Construction | Target | Actual drop | Total change | Gate 5 | Gate 10 |")
    say("|---|---|---|---|---|---|")
    builds = {
        "uniform drop, gains spread over all other tasks (paper)": lambda t: ms.planted_world(p_ref, types, t, 20),
        "drop concentrated in the most reliable tasks": lambda t: concentrated_world(p_ref, types, t, 20),
        "drop concentrated in the most reliable tasks, gains all in return": lambda t: concentrated_world(
            p_ref, types, t, 20, "return"
        ),
    }
    for label, build in builds.items():
        for t in ("multi", "exchange", "cancel"):
            if "return" in label and t == "return":
                continue
            p = build(t)
            drop = -100 * (p - p_ref)[types == t].mean()
            total = 100 * (p - p_ref).mean()
            ref, chg = ms.simulate(p_ref, p, rng)
            g5 = ms.gate(ref, chg, masks, cs[5], 5)[0].mean()
            g10 = ms.gate(ref, chg, masks, cs[10], 10)[0].mean()
            say(f"| {label} | {t} | {drop:.1f} | {total:+.1f} | {g5:.2f} | {g10:.2f} |")


def part_f(p_ref, types, scopes, masks, cs, rng):
    say("\n## F. Runs needed on a 1-point grid (smallest planted drop blocked in >= 80%; 2,000 sims each)\n")
    say("Monte Carlo standard error of each power estimate near 80% is about 0.9 points of power.\n")
    say("| Task type | Tasks | 3 runs | 5 runs | 10 runs |")
    say("|---|---|---|---|---|")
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
        rows.append([t, int((types == t).sum())] + cells)
        say(f"| {t} | {int((types == t).sum())} | " + " | ".join(str(c) if c else ">60" for c in cells) + " |")
    with open(OUT / "runs_needed_fine.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task_type", "tasks", "min_drop_3_runs", "min_drop_5_runs", "min_drop_10_runs"])
        w.writerows(rows)


def main():
    rng = np.random.default_rng(11)
    ms.SIMS = 2000
    types = ms.task_types()
    scopes, masks, _ = ms.scope_masks(types)
    scopes = list(scopes)
    ref = np.concatenate([ms.load("step2-baseline"), ms.load("change-C00")], axis=1)
    p_ref = ref.mean(axis=1)
    truth = ms.truth_cells()
    cs = {b: ms.calibrate(p_ref, masks, b, rng) for b in (3, 5, 10)}
    say(f"# Review checks (seed 11; gate boundaries C = {', '.join(f'{cs[b]:.2f}' for b in (3, 5, 10))})\n")
    part_a_b_c(ref, types, scopes, masks, truth, rng)
    part_d(p_ref, masks, cs, rng)
    part_e(p_ref, types, masks, cs, rng)
    part_f(p_ref, types, scopes, masks, cs, rng)
    (OUT / "review_checks.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
