# Review checks (seed 11; gate boundaries C = 2.97, 3.04, 3.18)

## A. Estimated effects with bootstrap 95% intervals (points)

| Change | Overall | Significant type effects (q < 0.05) |
|---|---|---|
| C02 | -1.9 [-4.6, +0.8] | none |
| C04 | +1.4 [-1.4, +3.8] | none |
| C05 | +0.0 [-2.5, +2.5] | none |
| C06 | +3.5 [+0.7, +6.1] | none |
| C09 | +1.3 [-0.5, +3.2] | return +9.8 [+3.7, +16.0] |
| C11 | +0.7 [-1.6, +2.9] | none |
| C14 | +9.5 [+7.1, +11.6] | exchange +14.0 [+9.2, +18.3]; modify_items +9.3 [+3.2, +15.7]; multi +12.0 [+8.0, +16.3]; return +10.3 [+4.7, +15.3] |
| C15 | -37.5 [-40.1, -35.0] | address_or_payment -36.3 [-45.6, -25.6]; cancel -46.2 [-53.1, -39.4]; exchange -33.1 [-37.5, -28.7]; modify_items -36.4 [-41.1, -31.4]; multi -48.7 [-52.7, -44.7]; no_action -26.5 [-33.0, -20.0]; return -29.2 [-34.5, -24.0] |
| C16 | +3.7 [+1.6, +5.8] | address_or_payment +13.7 [+5.6, +22.5] |
| C17 | +1.5 [-0.6, +3.7] | none |
| C20 | +1.1 [-1.0, +3.1] | none |
| C24 | -12.9 [-15.6, -10.2] | address_or_payment -21.3 [-33.1, -8.8]; cancel -30.0 [-42.5, -16.2]; multi -21.3 [-26.8, -15.7]; no_action -12.5 [-19.5, -5.5]; return -12.2 [-19.0, -4.5] |
| C25 | +6.4 [+4.1, +8.5] | multi +12.3 [+7.8, +17.0]; return +10.8 [+7.5, +14.0] |

## B. Shortcut wrong-verdict rate with run-level bootstrap 95% intervals

| Change | Truth | θ = 2 | θ = 5 |
|---|---|---|---|
| C02 | none | 70% [57, 82] | 37% [20, 56] |
| C04 | none | 70% [58, 82] | 34% [21, 48] |
| C05 | none | 65% [54, 76] | 33% [19, 46] |
| C06 | help | 39% [18, 64] | 58% [34, 81] |
| C09 | none | 58% [44, 72] | 22% [9, 38] |
| C11 | none | 62% [50, 74] | 26% [12, 42] |
| C14 | help | 6% [0, 22] | 12% [0, 31] |
| C15 | hurt | 0% [0, 0] | 0% [0, 0] |
| C16 | help | 34% [14, 56] | 58% [38, 78] |
| C17 | none | 64% [53, 74] | 28% [15, 43] |
| C20 | none | 58% [46, 70] | 24% [10, 38] |
| C24 | hurt | 1% [0, 4] | 6% [0, 16] |
| C25 | help | 16% [2, 33] | 36% [15, 60] |

## C. Type-level predictions

| Change | Type | Predicted | Estimate [95% CI] | Same direction? | CI excludes 0 |
|---|---|---|---|---|---|
| C04 | no_action | down | +1.5 [-3.5, +6.0] | no | no |
| C05 | no_action | down | -0.5 [-5.5, +4.0] | yes | no |
| C06 | exchange | down | +5.2 [+0.6, +9.4] | no | yes |
| C06 | modify_items | down | +0.0 [-5.7, +5.7] | no | no |
| C06 | multi | down | +4.7 [-2.3, +11.5] | no | no |
| C11 | exchange | down | +1.0 [-4.2, +5.8] | no | no |
| C11 | modify_items | down | -7.1 [-12.5, -0.7] | yes | yes |
| C11 | multi | down | +3.0 [-2.5, +8.2] | no | no |
| C16 | exchange | up | -2.3 [-6.7, +2.1] | no | no |
| C16 | modify_items | up | +3.6 [-1.4, +8.6] | yes | no |
| C17 | no_action | up | +2.5 [-1.0, +6.0] | yes | no |
| C17 | cancel | down | -10.0 [-19.4, -0.6] | yes | yes |
| C17 | return | down | +1.8 [-3.7, +7.0] | no | no |
| C17 | address_or_payment | down | +11.2 [+3.1, +19.4] | no | yes |
| C20 | multi | down | -0.3 [-6.3, +6.5] | yes | no |
| C25 | exchange | up | +6.0 [+1.5, +10.4] | yes | yes |

Point estimate in the predicted direction: 7 of 16. Bootstrap CI excludes 0: 5 of 16 (of which opposite to the prediction: 2). None is significant after BH correction (Table 2).

## D. Gate false-block rate on other null worlds (C calibrated on the reference only)

| Null world (same rates for reference and change) | Gate 3 | Gate 5 | Gate 10 |
|---|---|---|---|
| reference rates (calibration world) | 0.059 | 0.060 | 0.050 |
| C14 per-task rates | 0.045 | 0.045 | 0.036 |
| C24 per-task rates | 0.042 | 0.043 | 0.038 |
| C15 per-task rates | 0.026 | 0.029 | 0.030 |
| reference rates pulled halfway to 0.5 | 0.038 | 0.042 | 0.033 |
| reference rates, tasks shuffled across types | 0.056 | 0.056 | 0.048 |

## E. Gate detection for other constructions of a hidden 20-point regression

| Construction | Target | Actual drop | Total change | Gate 5 | Gate 10 |
|---|---|---|---|---|---|
| uniform drop, gains spread over all other tasks (paper) | multi | 18.5 | -0.0 | 0.96 | 1.00 |
| uniform drop, gains spread over all other tasks (paper) | exchange | 16.9 | +0.0 | 0.86 | 0.96 |
| uniform drop, gains spread over all other tasks (paper) | cancel | 20.0 | -0.0 | 0.53 | 0.69 |
| drop concentrated in the most reliable tasks | multi | 20.0 | -0.0 | 0.97 | 1.00 |
| drop concentrated in the most reliable tasks | exchange | 20.0 | +0.0 | 0.96 | 0.99 |
| drop concentrated in the most reliable tasks | cancel | 20.0 | -0.0 | 0.44 | 0.61 |
| drop concentrated in the most reliable tasks, gains all in return | multi | 20.0 | +0.0 | 0.97 | 1.00 |
| drop concentrated in the most reliable tasks, gains all in return | exchange | 20.0 | -0.0 | 0.95 | 0.99 |
| drop concentrated in the most reliable tasks, gains all in return | cancel | 20.0 | +0.0 | 0.46 | 0.61 |

## F. Runs needed on a 1-point grid (smallest planted drop blocked in >= 80%; 2,000 sims each)

Monte Carlo standard error of each power estimate near 80% is about 0.9 points of power.

| Task type | Tasks | 3 runs | 5 runs | 10 runs |
|---|---|---|---|---|
| address_or_payment | 8 | 33 | 28 | 24 |
| cancel | 8 | 31 | 26 | 23 |
| exchange | 24 | 19 | 17 | 14 |
| modify_items | 14 | 23 | 19 | 16 |
| multi | 30 | 18 | 15 | 13 |
| no_action | 10 | 21 | 18 | 16 |
| return | 20 | 21 | 19 | 15 |
