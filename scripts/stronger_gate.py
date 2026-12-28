"""Subset, skip-fail, and anytime-valid gates on the saved runs (both agent models).

Reuse method_sim worlds and robustness replay; write research/analysis/stronger/*.csv and summary.md.

Usage: uv run python research/scripts/stronger_gate.py
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import method_sim as ms  # noqa: E402
import robustness as rb  # noqa: E402

OUT = Path("research/analysis/stronger")
ALPHA = 0.05
LAMBDAS = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
MAX_ROUNDS = 14
SIMS = 4000
DRAWS = 2000
MODELS = {
    "gpt-4.1-mini": ("step2-baseline", "change-C00", "change-", ms.CHANGES, "research/analysis/true_effects.csv"),
    "qwen-3-32b": (
        "qwen-baseline",
        "qwen-change-C00",
        "qwen-change-",
        ["C02", "C04", "C05", "C06", "C09", "C11", "C17", "C25"],
        "research/analysis/qwen/true_effects.csv",
    ),
}
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def write(rows, name):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def simulate(p_ref, p_chg, rng, sims):
    ref = (rng.random((sims, len(p_ref), ms.REF_ROUNDS)) < p_ref[None, :, None]).astype(np.int32)
    chg = (rng.random((sims, len(p_chg), MAX_ROUNDS)) < p_chg[None, :, None]).astype(np.int32)
    return ref, chg


def mixed(ref, skip_pass=True):
    s = ref.sum(axis=-1)
    return (s > 0) & ((s < ref.shape[-1]) | (not skip_pass))


def subset_z(ref, chg, keep, masks, k):
    n_ref = ref.shape[-1]
    ref_sum, chg_sum = ref.sum(axis=-1), chg[..., :k].sum(axis=-1)
    p_pool = (ref_sum + chg_sum) / (n_ref + k)
    var = p_pool * (1 - p_pool) * (1 / n_ref + 1 / k) * keep
    diff = (chg_sum / k - ref_sum / n_ref) * keep
    se = np.sqrt(var @ masks.T.astype(float))
    z = (diff @ masks.T.astype(float)) / np.maximum(se, 1e-12)
    return np.where(se > 0, z, 0.0)


def subset_gate(ref, chg, masks, c, budget, skip_pass=True):
    keep = mixed(ref, skip_pass)
    blocked = np.zeros(len(ref), bool)
    rounds = np.full(len(ref), budget)
    for k in range(1, budget + 1):
        new = ~blocked & (subset_z(ref, chg, keep, masks, k) < -c).any(axis=1)
        rounds[new] = k
        blocked |= new
    return blocked, rounds, rounds * keep.sum(axis=1)


def calibrate_subset(p_ref, masks, budget, rng, skip_pass=True):
    ref, chg = simulate(p_ref, p_ref, rng, SIMS)
    keep = mixed(ref, skip_pass)
    min_z = np.full(SIMS, np.inf)
    for k in range(1, budget + 1):
        min_z = np.minimum(min_z, subset_z(ref, chg, keep, masks, k).min(axis=1))
    return float(-np.quantile(min_z, 0.05))


def e_gate(ref, chg, masks, budget):
    threshold = np.log(len(masks) / ALPHA)
    m = masks.T.astype(float)
    blocked = np.zeros(len(ref), bool)
    rounds = np.full(len(ref), budget)
    d = chg[..., :budget] - ref[..., :budget]
    up = np.cumsum(d == 1, axis=-1)
    down = np.cumsum(d == -1, axis=-1)
    for k in range(1, budget + 1):
        n_up, n_down = up[..., k - 1] @ m, down[..., k - 1] @ m
        log_w = n_up[..., None] * np.log1p(-LAMBDAS) + n_down[..., None] * np.log1p(LAMBDAS)
        log_mix = np.logaddexp.reduce(log_w, axis=-1) - np.log(len(LAMBDAS))
        new = ~blocked & (log_mix >= threshold).any(axis=1)
        rounds[new] = k
        blocked |= new
    return blocked, rounds, rounds * ref.shape[1]


def measured_world(chg, p_ref, types, cells, name):
    if cells.get((name, "overall"), "none") != "none":
        return chg.mean(axis=1)
    p = p_ref.copy()
    for t in set(types):
        if cells.get((name, t), "none") != "none":
            p[types == t] = chg.mean(axis=1)[types == t]
    return p


def full_gate(ref, chg, masks, c, budget):
    blocked, rounds, _ = ms.gate(ref, chg, masks, c, budget)
    return blocked, rounds, rounds * ref.shape[1]


def methods(cs, cs_sub, cs_fail, full_budgets, sub_budgets):
    out = {}
    for b in full_budgets:
        out[f"skipfail{b}"] = lambda r, c, m, b=b: subset_gate(r, c, m, cs_fail[b], b, skip_pass=False)
    for b in full_budgets:
        out[f"gate{b}"] = lambda r, c, m, b=b: full_gate(r, c, m, cs[b], b)
        out[f"subset{b}"] = lambda r, c, m, b=b: subset_gate(r, c, m, cs_sub[b], b)
    for b in sub_budgets:
        out[f"subset{b}"] = lambda r, c, m, b=b: subset_gate(r, c, m, cs_sub[b], b)
    for b in full_budgets:
        out[f"anytime{b}"] = lambda r, c, m, b=b: e_gate(r, c, m, b)
    return out


def run_methods(fns, ref, chg, masks):
    row = {}
    for name, fn in fns.items():
        ms.SIMS = len(ref)
        blocked, rounds, convs = fn(ref, chg, masks)
        row[f"{name}_block"] = round(float(blocked.mean()), 4)
        row[f"{name}_runs"] = round(float(rounds.mean()), 2)
        row[f"{name}_convs"] = round(float(convs.mean()))
    return row


def detection_limit(p_ref, types, t, masks, fn, rng):
    for drop in range(5, 61):
        p = ms.planted_world(p_ref, types, t, drop)
        ref, chg = simulate(p_ref, p, rng, 2000)
        ms.SIMS = 2000
        if fn(ref, chg, masks)[0].mean() >= 0.8:
            return round(-100 * (p - p_ref)[types == t].mean())
    return ""


def run_model(label, base_run, c00_run, prefix, changes, truth_path, rng):
    types = ms.task_types()
    scopes, masks, margins = ms.scope_masks(types)
    scopes = list(scopes)
    base, c00 = ms.load(base_run), ms.load(c00_run)
    p_ref = np.concatenate([base, c00], axis=1).mean(axis=1)
    chgs = {c: ms.load(f"{prefix}{c}") for c in changes}
    cells = {(r["change"], r["scope"]): r["truth"] for r in csv.DictReader(open(truth_path))}
    tag = label.replace("-", "").replace(".", "")

    ms.SIMS = SIMS
    cs = {b: ms.calibrate(p_ref, masks, b, rng) for b in (5, 10)}
    ref0, _ = simulate(p_ref, p_ref, rng, SIMS)
    kept = mixed(ref0).sum(axis=1).mean()
    eq = {b: int(b * len(types) / kept) for b in (5, 10)}
    cs_sub = {b: calibrate_subset(p_ref, masks, b, rng) for b in (5, 10, *eq.values())}
    cs_fail = {b: calibrate_subset(p_ref, masks, b, rng, skip_pass=False) for b in (5, 10)}
    fns = methods(cs, cs_sub, cs_fail, (5, 10), eq.values())

    say(f"## {label}\n")
    say(
        f"Subset: {kept:.1f} of {len(types)} tasks mixed in 10 reference runs on average "
        f"(real baseline: {int(mixed(base).sum())}). Equal-cost subset budgets: "
        + ", ".join(f"{b} full runs = {e} subset runs" for b, e in eq.items())
        + ". Boundaries: "
        + ", ".join(f"full B={b} C={c:.2f}" for b, c in cs.items())
        + "; "
        + ", ".join(f"subset B={b} C={c:.2f}" for b, c in cs_sub.items())
        + f". Anytime-valid threshold W >= {len(masks)}/{ALPHA} = {len(masks) / ALPHA:.0f}.\n"
    )

    worlds = [("identical", p_ref.copy())]
    worlds += [(f"measured-{n}", measured_world(chgs[n], p_ref, types, cells, n)) for n in changes]
    worlds += [(f"planted-{t}-{d}", ms.planted_world(p_ref, types, t, d)) for t, d in ms.PLANTED]
    sim = []
    for name, p in worlds:
        true_eff = 100 * ((p - p_ref) @ masks.T) / masks.sum(axis=1)
        bad = [s for s, e, m in zip(scopes, true_eff, margins, strict=True) if e <= -m]
        ref, chg = simulate(p_ref, p, rng, SIMS)
        sim.append(
            {
                "world": name,
                "should_block": bool(bad),
                "bad_scopes": " ".join(bad) or "-",
                **run_methods(fns, ref, chg, masks),
            }
        )
    write(sim, f"{tag}_sim.csv")
    cols = ["gate5", "skipfail5", f"subset{eq[5]}", "anytime5", "gate10", "skipfail10", f"subset{eq[10]}", "anytime10"]
    say("Simulated worlds: block rate (mean conversations used)\n")
    say("| World | Should block | " + " | ".join(cols) + " |")
    say("|---|---|" + "---|" * len(cols))
    for r in sim:
        say(
            f"| {r['world']} | {'yes' if r['should_block'] else 'no'} | "
            + " | ".join(f"{r[f'{c}_block']:.2f} ({r[f'{c}_convs']})" for c in cols)
            + " |"
        )
    same = [("gate5", "subset5"), ("gate10", "subset10")]
    say(
        "\nSubset at the same number of runs (block rate, full vs subset): "
        + "; ".join(
            f"{r['world']} " + ", ".join(f"{r[f'{a}_block']:.2f}/{r[f'{b}_block']:.2f}" for a, b in same)
            for r in sim
            if r["world"].startswith(("identical", "planted"))
        )
        + "\n"
    )

    replay_rows = []
    sources = {"C00": c00, **chgs}
    for t, drop in rb.PLANT:
        planted = rb.plant(c00, types, t, drop, rng)
        sources[f"C00 + {t} -{round(100 * (c00[types == t].mean() - planted[types == t].mean()))}"] = planted
    rfns = {
        "gate5": fns["gate5"],
        "skipfail5": fns["skipfail5"],
        f"subset{eq[5]}": fns[f"subset{eq[5]}"],
        "anytime10": fns["anytime10"],
    }
    for name, chg in sources.items():
        ref_d = np.stack([base[:, rng.permutation(10)] for _ in range(DRAWS)])
        chg_d = np.stack([chg[:, rng.permutation(10)] for _ in range(DRAWS)])
        chg_d = np.concatenate([chg_d, np.zeros(chg_d.shape[:2] + (MAX_ROUNDS - 10,), np.int32)], axis=2)
        replay_rows.append({"change_rounds": name, **run_methods(rfns, ref_d, chg_d, masks)})
    write(replay_rows, f"{tag}_replay.csv")
    say(f"Replay on real rounds ({DRAWS} random orders): block rate (mean conversations used)\n")
    say("| Change rounds | " + " | ".join(rfns) + " |")
    say("|---|" + "---|" * len(rfns))
    for r in replay_rows:
        say(
            f"| {r['change_rounds']} | " + " | ".join(f"{r[f'{c}_block']:.2f} ({r[f'{c}_convs']})" for c in rfns) + " |"
        )

    stable = ~mixed(base)
    blind = []
    for name, chg in chgs.items():
        sig = [s for s in scopes if cells.get((name, s), "none") != "none"]
        for s in sig:
            m = masks[scopes.index(s)]
            total = 100 * (chg.mean(axis=1) - p_ref)[m].mean()
            gap = 100 * (chg.mean(axis=1) - p_ref)
            blind.append(
                {
                    "change": name,
                    "scope": s,
                    "effect": round(total, 1),
                    "on_skipped_tasks": round(gap[m & stable].sum() / m.sum(), 1),
                    "on_always_failed_tasks": round(gap[m & (base.sum(axis=1) == 0)].sum() / m.sum(), 1),
                }
            )
    if blind:
        write(blind, f"{tag}_blind_spot.csv")
        say("\nMeasured effects and the part on tasks the subset skips (points)\n")
        say("| Change | Scope | Effect | On always-pass or always-fail tasks | On always-fail tasks |")
        say("|---|---|---|---|---|")
        for r in blind:
            say(
                f"| {r['change']} | {r['scope']} | {r['effect']:+.1f} | {r['on_skipped_tasks']:+.1f} | "
                f"{r['on_always_failed_tasks']:+.1f} |"
            )

    lim = []
    lfns = {
        "gate10": fns["gate10"],
        "skipfail10": fns["skipfail10"],
        f"subset{eq[10]}": fns[f"subset{eq[10]}"],
        "anytime10": fns["anytime10"],
    }
    for t in scopes[1:]:
        lim.append(
            {
                "task_type": t,
                "tasks": int((types == t).sum()),
                **{k: detection_limit(p_ref, types, t, masks, f, rng) for k, f in lfns.items()},
            }
        )
    write(lim, f"{tag}_detection_limits.csv")
    say("\nSmallest hidden drop per type blocked in >= 80% of experiments (points; 2,000 sims each)\n")
    say("| Task type | Tasks | " + " | ".join(lfns) + " |")
    say("|---|---|" + "---|" * len(lfns))
    for r in lim:
        say(f"| {r['task_type']} | {r['tasks']} | " + " | ".join(str(r[k]) or ">60" for k in lfns) + " |")
    say()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(31)
    say("# Stronger gates on the saved runs (seed 31)\n")
    for label, args in MODELS.items():
        run_model(label, *args, rng)
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
