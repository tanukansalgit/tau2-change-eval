# Qwen-3-32B agent: main analyses (seed 21)

Identical agent, 20 runs: totals 47.4-60.5 (spread 13.2, SD 3.2); mean p(1-p) 0.137; mixed tasks 90 of 114.

## 1. True effects

Null check (C00 vs baseline): nothing significant.

| Change | Overall [95% CI] | q | Significant type effects |
|---|---|---|---|
| C02 | -1.2 [-3.2, +0.8] | 0.807 | none |
| C04 | -0.2 [-2.4, +1.8] | 1.000 | none |
| C05 | +2.0 [-1.1, +5.1] | 0.697 | none |
| C06 | -5.4 [-7.6, -3.0] | 0.019 | none |
| C09 | -0.5 [-2.4, +1.2] | 0.918 | none |
| C11 | -1.1 [-3.2, +1.0] | 0.807 | none |
| C17 | +1.6 [-1.1, +4.1] | 0.769 | none |
| C25 | +1.5 [-0.4, +3.3] | 0.769 | none |

## 2. The shortcut (one reference run vs one change run; C00 vs baseline: 100 pairs, others: 200)

| Change | Truth | Wrong at θ = 2 [95% CI] | Wrong at θ = 5 [95% CI] |
|---|---|---|---|
| C00 | none | 62% [42, 79] | 25% [7, 42] |
| C02 | none | 55% [38, 70] | 24% [8, 40] |
| C04 | none | 56% [40, 70] | 24% [10, 38] |
| C05 | none | 73% [56, 88] | 44% [25, 62] |
| C06 | hurt | 23% [7, 42] | 46% [22, 68] |
| C09 | none | 52% [36, 67] | 18% [7, 32] |
| C11 | none | 59% [42, 73] | 26% [11, 41] |
| C17 | none | 71% [56, 84] | 38% [22, 53] |
| C25 | none | 57% [38, 72] | 22% [9, 39] |

## 3. Gate on simulated worlds (boundary calibrated on Qwen's reference: B = 3: C = 2.91, B = 5: C = 2.98, B = 10: C = 3.06)

| World | Should block | Shortcut | Total, 10 runs | Gate 3 | Gate 5 | Gate 10 (runs used) |
|---|---|---|---|---|---|---|
| identical | no | 0.32 | 0.06 | 0.05 | 0.05 | 0.06 (9.6) |
| measured-C02 | no | 0.32 | 0.05 | 0.05 | 0.05 | 0.05 (9.7) |
| measured-C04 | no | 0.33 | 0.06 | 0.05 | 0.05 | 0.05 (9.7) |
| measured-C05 | no | 0.32 | 0.05 | 0.04 | 0.05 | 0.05 (9.7) |
| measured-C06 | yes | 0.73 | 0.97 | 0.44 | 0.59 | 0.78 (5.5) |
| measured-C09 | no | 0.33 | 0.05 | 0.05 | 0.05 | 0.05 (9.7) |
| measured-C11 | no | 0.34 | 0.05 | 0.05 | 0.06 | 0.05 (9.6) |
| measured-C17 | no | 0.33 | 0.06 | 0.05 | 0.06 | 0.05 (9.7) |
| measured-C25 | no | 0.32 | 0.05 | 0.04 | 0.05 | 0.05 (9.7) |
| planted-multi-10 | no | 0.33 | 0.05 | 0.24 | 0.36 | 0.53 (7.3) |
| planted-multi-20 | yes | 0.34 | 0.05 | 0.84 | 0.96 | 1.00 (2.5) |
| planted-exchange-10 | no | 0.33 | 0.06 | 0.21 | 0.31 | 0.46 (7.6) |
| planted-exchange-20 | yes | 0.34 | 0.05 | 0.78 | 0.92 | 0.99 (2.9) |
| planted-cancel-10 | no | 0.32 | 0.05 | 0.07 | 0.08 | 0.10 (9.5) |
| planted-cancel-20 | yes | 0.33 | 0.05 | 0.16 | 0.25 | 0.39 (8.2) |

## 4. Replay on the real Qwen rounds (gate budget 5)

| Change rounds | Shortcut blocks | Gate blocks | Runs used |
|---|---|---|---|
| C00 | 0.31 | 0.07 | 4.9 |
| C02 | 0.35 | 0.00 | 5.0 |
| C04 | 0.28 | 0.31 | 4.4 |
| C05 | 0.23 | 0.00 | 5.0 |
| C06 | 0.77 | 0.46 | 4.2 |
| C09 | 0.31 | 0.00 | 5.0 |
| C11 | 0.38 | 0.05 | 4.9 |
| C17 | 0.22 | 0.00 | 5.0 |
| C25 | 0.16 | 0.00 | 5.0 |
| C00 + multi -20 | 0.29 | 0.99 | 2.2 |
| C00 + exchange -17 | 0.29 | 0.84 | 2.7 |
| C00 + cancel -20 | 0.28 | 0.18 | 4.7 |
| C00 + multi -10 | 0.31 | 0.28 | 4.3 |
| C00 + exchange -11 | 0.31 | 0.47 | 3.9 |
| C00 + cancel -11 | 0.31 | 0.06 | 4.9 |

## 5. Runs needed (smallest planted drop blocked in >= 80%; 2,000 sims each)

| Task type | Tasks | 3 runs | 5 runs | 10 runs |
|---|---|---|---|---|
| address_or_payment | 8 | 32 | 28 | 23 |
| cancel | 8 | 33 | 28 | 24 |
| exchange | 24 | 18 | 16 | 12 |
| modify_items | 14 | 20 | 17 | 14 |
| multi | 30 | 18 | 15 | 13 |
| no_action | 10 | 24 | 21 | 18 |
| return | 20 | 21 | 17 | 15 |

## 6. Same change, two agent models (overall effect, points)

| Change | gpt-4.1-mini | Qwen-3-32B |
|---|---|---|
| C02 | -1.9 (none) | -1.2 (none) |
| C04 | +1.4 (none) | -0.2 (none) |
| C05 | +0.0 (none) | +2.0 (none) |
| C06 | +3.5 (help) | -5.4 (hurt) |
| C09 | +1.3 (none) | -0.5 (none) |
| C11 | +0.7 (none) | -1.1 (none) |
| C17 | +1.5 (none) | +1.6 (none) |
| C25 | +6.4 (help) | +1.5 (none) |
