"""Simulate the per-type gate and simpler baselines on worlds with known truth.

Worlds (true pass probability per task):
  reference  pooled baseline + C00 rate per task.
  measured   one per change. The task's observed rate where part 1 found a real effect,
             the reference rate elsewhere (overall significant -> observed for every task;
             otherwise only for significant types; no significant effect -> a true null).
  planted    synthetic hidden regressions. One task type drops by D points while the
             other tasks rise so that the total is unchanged.

A world SHOULD BE BLOCKED if the true overall effect is <= -MARGIN_OVERALL or any type's
true effect is <= -MARGIN_TYPE.

Each simulated experiment draws REF_ROUNDS fresh reference rounds (the team's history)
and up to MAX_ROUNDS change rounds. Methods:
  shortcut     one reference round vs one change round; block if the total drops >= THETA.
  fixed-N      N change rounds vs all reference rounds; block if the one-sided z-test on
               the total is significant (z < -1.645).
  gate         after each change round, z-test the total and every task type; block as
               soon as any scope is clearly worse (z < -C); ship after the round budget.
               C is calibrated per budget so the identical-agent world is falsely blocked
               5% of the time. Budgets: GATE_BUDGETS change rounds.

Usage: uv run python research/scripts/method_sim.py
"""

import csv
from pathlib import Path

import numpy as np

RUNS = Path("research/runs")
OUT = Path("research/analysis")
REF_ROUNDS = 10
MAX_ROUNDS = 10
MARGIN_OVERALL = 5.0
MARGIN_TYPE = 10.0
THETA = 2.0
FIXED_N = [1, 3, 5, 10]
GATE_BUDGETS = [3, 5, 10]
SIMS = 4000
CHANGES = ["C02", "C04", "C05", "C06", "C09", "C14", "C15", "C16", "C17", "C20", "C24", "C11", "C25"]
PLANTED = [("multi", 10), ("multi", 20), ("exchange", 10), ("exchange", 20), ("cancel", 10), ("cancel", 20)]


def load(run):
    rows = sorted(csv.DictReader(open(RUNS / run / "per_task.csv")), key=lambda r: int(r["task_id"]))
    rounds = sorted((k for k in rows[0] if k.startswith("round_")), key=lambda k: int(k[6:]))
    return np.array([[int(r[k]) for k in rounds] for r in rows])


def task_types():
    rows = {r["task_id"]: r["task_type"] for r in csv.DictReader(open("research/task_types.csv"))}
    return np.array([rows[i] for i in sorted(rows, key=int)])


def truth_cells():
    return {(r["change"], r["scope"]): r["truth"] for r in csv.DictReader(open(OUT / "true_effects.csv"))}


def measured_world(name, p_ref, types, cells):
    p_obs = load(f"change-{name}").mean(axis=1)
    if cells.get((name, "overall"), "none") != "none":
        return p_obs
    p = p_ref.copy()
    for t in set(types):
        if cells.get((name, t), "none") != "none":
            p[types == t] = p_obs[types == t]
    return p


def planted_world(p_ref, types, target, drop):
    p = p_ref.copy()
    hit = types == target
    p[hit] = np.clip(p[hit] - drop / 100, 0, 1)
    lost = (p_ref - p).sum()
    rest = ~hit
    for _ in range(50):
        room = np.where(rest, 1 - p, 0)
        if lost <= 1e-9 or room.sum() <= 0:
            break
        add = np.minimum(room, lost * room / room.sum())
        p += add
        lost -= add.sum()
    return p


def check_runs(ref, chg, types):
    """Raise ValueError if the arrays do not fit the gate: tasks x runs of 0/1, with REF_ROUNDS reference runs."""
    if ref.ndim != 2 or ref.shape[1] != REF_ROUNDS:
        raise ValueError(f"ref must be tasks x {REF_ROUNDS} runs, got shape {ref.shape}")
    if chg.ndim != 2 or len(chg) != len(ref) or len(types) != len(ref):
        raise ValueError(f"ref, chg and types must cover the same tasks: {len(ref)}, {len(chg)}, {len(types)}")
    if not (np.isin(ref, (0, 1)).all() and np.isin(chg, (0, 1)).all()):
        raise ValueError("results must be 1 (pass) or 0 (fail)")


def scope_masks(types):
    scopes = ["overall"] + sorted(set(types))
    masks = np.array([np.ones(len(types), bool) if s == "overall" else types == s for s in scopes])
    margins = np.array([MARGIN_OVERALL] + [MARGIN_TYPE] * (len(scopes) - 1))
    return scopes, masks, margins


def stats(ref_sum, chg_sum, k, masks):
    p_ref = ref_sum / REF_ROUNDS
    p_chg = chg_sum / k
    p_pool = (ref_sum + chg_sum) / (REF_ROUNDS + k)
    var = p_pool * (1 - p_pool) * (1 / REF_ROUNDS + 1 / k)
    n = masks.sum(axis=1)
    eff = 100 * ((p_chg - p_ref) @ masks.T) / n
    se = np.maximum(100 * np.sqrt(var @ masks.T) / n, 1e-9)
    return eff, se


def simulate(p_ref, p_chg, rng):
    ref = (rng.random((SIMS, len(p_ref), REF_ROUNDS)) < p_ref[None, :, None]).astype(np.int32)
    chg = (rng.random((SIMS, len(p_chg), MAX_ROUNDS)) < p_chg[None, :, None]).astype(np.int32)
    return ref, chg


def calibrate(p_ref, masks, budget, rng):
    ref, chg = simulate(p_ref, p_ref, rng)
    ref_sum = ref.sum(axis=2)
    min_z = np.full(SIMS, np.inf)
    for k in range(1, budget + 1):
        eff, se = stats(ref_sum, chg[:, :, :k].sum(axis=2), k, masks)
        min_z = np.minimum(min_z, (eff / se).min(axis=1))
    return float(-np.quantile(min_z, 0.05))


def gate(ref, chg, masks, c, budget):
    ref_sum = ref.sum(axis=2)
    blocked = np.zeros(SIMS, bool)
    rounds = np.full(SIMS, budget)
    blocked_scope = np.full(SIMS, -1)
    for k in range(1, budget + 1):
        eff, se = stats(ref_sum, chg[:, :, :k].sum(axis=2), k, masks)
        worse = eff / se < -c
        new = ~blocked & worse.any(axis=1)
        blocked_scope[new] = np.argmax(worse[new], axis=1)
        rounds[new] = k
        blocked |= new
    return blocked, rounds, blocked_scope


def evaluate(name, p_ref, p_chg, scopes, masks, margins, cs, rng):
    ref, chg = simulate(p_ref, p_chg, rng)
    true_eff = 100 * ((p_chg - p_ref) @ masks.T) / masks.sum(axis=1)
    bad = [s for s, e, m in zip(scopes, true_eff, margins, strict=True) if e <= -m]
    should_block = bool(bad)

    d = 100 * (chg[:, :, 0].mean(axis=1) - ref[:, :, 0].mean(axis=1))
    row = {
        "world": name,
        "true_effects": " ".join(f"{s}={e:+.1f}" for s, e in zip(scopes, true_eff, strict=True)),
        "should_block": should_block,
        "bad_scopes": " ".join(bad) or "-",
        "shortcut_block": (d <= -THETA).mean(),
    }
    ref_sum = ref.sum(axis=2)
    for n in FIXED_N:
        eff, se = stats(ref_sum, chg[:, :, :n].sum(axis=2), n, masks[:1])
        row[f"fixed{n}_block"] = (eff[:, 0] / se[:, 0] < -1.645).mean()
    for budget, c in cs.items():
        blocked, rounds, where = gate(ref, chg, masks, c, budget)
        row[f"gate{budget}_block"] = blocked.mean()
        row[f"gate{budget}_rounds"] = rounds.mean()
        if budget == max(cs):
            hit = where[blocked]
            row["gate_blocked_on"] = (
                " ".join(f"{scopes[i]}:{(hit == i).mean():.2f}" for i in range(len(scopes)) if (hit == i).any()) or "-"
            )
    return row


def main():
    rng = np.random.default_rng(1)
    types = task_types()
    scopes, masks, margins = scope_masks(types)
    p_ref = np.concatenate([load("step2-baseline"), load("change-C00")], axis=1).mean(axis=1)
    cells = truth_cells()
    cs = {b: calibrate(p_ref, masks, b, rng) for b in GATE_BUDGETS}
    print(
        "gate boundaries (identical agent falsely blocked 5%): "
        + ", ".join(f"{b} rounds: z < -{c:.2f}" for b, c in cs.items())
        + f"; should-block margins: total {MARGIN_OVERALL:.0f} pts, each type {MARGIN_TYPE:.0f} pts; "
        f"{REF_ROUNDS} reference rounds\n"
    )

    worlds = [("identical", p_ref.copy())]
    worlds += [(f"measured-{n}", measured_world(n, p_ref, types, cells)) for n in CHANGES if (n, "overall") in cells]
    worlds += [(f"planted-{t}-{dr}", planted_world(p_ref, types, t, dr)) for t, dr in PLANTED]

    rows = [evaluate(name, p_ref, p, scopes, masks, margins, cs, rng) for name, p in worlds]
    print("Share of experiments that BLOCK the change (gate columns: block rate / mean rounds used)")
    print(
        f"{'world':22s} {'block?':6s} {'shortcut':>8s} "
        + " ".join(f"{'total' + str(n):>7s}" for n in FIXED_N)
        + " "
        + " ".join(f"{'gate' + str(b):>11s}" for b in GATE_BUDGETS)
        + "  bad scopes / where gate10 blocked"
    )
    for r in rows:
        print(
            f"{r['world']:22s} {'yes' if r['should_block'] else 'no':6s} {r['shortcut_block']:8.2f} "
            + " ".join(f"{r[f'fixed{n}_block']:7.2f}" for n in FIXED_N)
            + " "
            + " ".join(f"{r[f'gate{b}_block']:5.2f}/{r[f'gate{b}_rounds']:4.1f}" for b in GATE_BUDGETS)
            + f"  {r['bad_scopes']} / {r['gate_blocked_on']}"
        )
    with open(OUT / "method_sim.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
