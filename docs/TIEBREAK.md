# EER TIE-BREAK — measured under weighted draws

`validate_d.py` V2 compared the two tie-break rules at **unit weights** and reported 0.0e+00 on Experiment A and 2.2e-04 on Experiment D. **That was the wrong place to look, and it understated the defect.**

The vertex bootstrap never runs at unit weights. It runs at integer speaker multiplicities, so FRR and FAR take fewer distinct values, ties at the minimum |FRR − FAR| are far more common, and the two rules diverge further. Every interval in this project comes from those draws.

| where | at unit weights | under weighted draws (max) |
|---|---:|---:|
| Experiment A, 3,840 trials | 0.0e+00 | **0.0063** |
| Experiment D, 2,880 trials | 2.2e-04 | **0.0063** |

So the honest figure is **0.006**, not 2.2e-04 — the same order as the null band (0.007–0.037) and a fifth of the smallest effect Experiment D claims (0.025). It is not a rounding difference.

## Does any published Experiment A conclusion move?

The confirmatory family is all 91 pairwise encoder comparisons, Holm at family-wise α = 0.05, on the frozen `scores.csv` and the draws `integrity_pass.py` used (seed 20260828, B = 20,000).

| | survivors of 91 |
|---|---:|
| `eer_w` — as published in `INTEGRITY_PASS.md` | **28** |
| `eer_exact` — corrected tie-break | **28** |
| decisions that change | **0** |

## Would the defect have changed Experiment D?

Experiment D already uses the corrected rule. This is the counterfactual: had it used `eer_w`, would F1 have come out differently?

| estimator | encoders improving under Holm |
|---|---:|
| `eer_w` | 14 of 14 |
| `eer_exact` (what D reports) | 14 of 14 |

The most robust finding in Experiment A — CAMPPlus has the highest error of the fourteen, surviving all 13 of its comparisons — stands at **13/13** under the published estimator and **13/13** under the corrected one.
