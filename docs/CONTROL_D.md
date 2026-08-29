# CONTROL — expressiveness, or just acoustic diversity?

## Verdict: COMPOSITION — spread does not substitute for state coverage

`PROTOCOL_D.md` amendment 3, which fixed these arms, the duration constraint and the reading rule **before this was computed**. It is a **post-hoc control** — written after F1 was seen — and is labelled one everywhere.

## Why the control was needed

`mixed6` differs from `neutral` in two ways at once: it holds **expressive** material, and it has more **acoustic spread**. F1 cannot separate them, and this project's own calibration is the reason it matters — clip selection alone moves EER 0.007–0.037 while the weakest F1 effect is 0.025. If spread is doing the work then the instruction is *use varied clips*, which is a different product built on the same data.

Two **neutral-only** arms, 18 clips, matched on minutes and count exactly as every other arm, drawn from the frozen neutral pool so the trial subset is untouched and all arms stay paired. Dispersion = mean squared distance to the set's own centroid = `1 − ‖c‖²`. **Selection runs per encoder in that encoder's own space, which gives the diversity hypothesis its best possible case.**

## Did the manipulation have any grip?

| encoder | `neutral_tight` | `neutral` (random) | `neutral_spread` | median `only_s` | `mixed6` | mixed6 reachable? |
|---|---:|---:|---:|---:|---:|---|
| `campplus` | 0.2145 | 0.2979 | 0.3656 | 0.3402 | 0.5192 | **no** |
| `ecapa` | 0.3524 | 0.4293 | 0.4908 | 0.5059 | 0.6711 | **no** |
| `redimnet2_b6` | 0.2634 | 0.3292 | 0.3812 | 0.4120 | 0.5564 | **no** |
| `redimnet_M_vb2` | 0.2401 | 0.2975 | 0.3463 | 0.3382 | 0.5357 | **no** |
| `redimnet_M_vb2_ptn` | 0.2219 | 0.2752 | 0.3234 | 0.3085 | 0.5050 | **no** |
| `redimnet_S_vb2` | 0.2407 | 0.3042 | 0.3506 | 0.3443 | 0.5352 | **no** |
| `redimnet_S_vb2_ptn` | 0.2185 | 0.2785 | 0.3248 | 0.3145 | 0.5034 | **no** |
| `redimnet_b2` | 0.2534 | 0.3172 | 0.3743 | 0.4210 | 0.5794 | **no** |
| `redimnet_b3` | 0.2944 | 0.3631 | 0.4208 | 0.4431 | 0.6087 | **no** |
| `redimnet_b3_ptn` | 0.2485 | 0.3096 | 0.3619 | 0.3993 | 0.5696 | **no** |
| `redimnet_b5` | 0.2834 | 0.3494 | 0.4075 | 0.4531 | 0.5929 | **no** |
| `redimnet_b5_ptn` | 0.2485 | 0.3084 | 0.3615 | 0.4178 | 0.5577 | **no** |
| `redimnet_b6` | 0.2419 | 0.3007 | 0.3502 | 0.3816 | 0.5230 | **no** |
| `redimnet_b6_lm` | 0.2842 | 0.3508 | 0.4014 | 0.4322 | 0.5683 | **no** |

`mixed6`'s dispersion is reachable by a neutral-only set on **0 of 14** encoders.

## The comparison

ΔEER against the `neutral` baseline, pooled expressive. Negative is better.

| encoder | `mixed6` | `neutral_spread` | `neutral_tight` | share explained | `mixed6` − `spread` | 95% CI | Holm |
|---|---:|---:|---:|---:|---:|---|---|
| `campplus` | -0.1065 | -0.0127 | +0.0200 | +12% | -0.0937 | [-0.1210, -0.0553] | yes |
| `ecapa` | -0.1000 | +0.0062 | -0.0060 | -6% | -0.1063 | [-0.1325, -0.0489] | yes |
| `redimnet2_b6` | -0.0608 | +0.0017 | +0.0077 | -3% | -0.0625 | [-0.0928, -0.0203] | yes |
| `redimnet_M_vb2` | -0.0344 | +0.0015 | -0.0015 | -4% | -0.0358 | [-0.0720, -0.0109] | yes |
| `redimnet_M_vb2_ptn` | -0.0252 | +0.0062 | +0.0048 | -25% | -0.0315 | [-0.0612, -0.0081] | yes |
| `redimnet_S_vb2` | -0.0575 | +0.0021 | -0.0012 | -4% | -0.0596 | [-0.0847, -0.0193] | yes |
| `redimnet_S_vb2_ptn` | -0.0473 | +0.0060 | +0.0012 | -13% | -0.0533 | [-0.0823, -0.0141] | yes |
| `redimnet_b2` | -0.0935 | +0.0048 | -0.0044 | -5% | -0.0983 | [-0.1335, -0.0440] | yes |
| `redimnet_b3` | -0.0688 | +0.0017 | +0.0048 | -2% | -0.0704 | [-0.1000, -0.0287] | yes |
| `redimnet_b3_ptn` | -0.0813 | -0.0017 | +0.0012 | +2% | -0.0796 | [-0.1209, -0.0345] | yes |
| `redimnet_b5` | -0.0702 | +0.0017 | +0.0031 | -2% | -0.0719 | [-0.0943, -0.0252] | yes |
| `redimnet_b5_ptn` | -0.0813 | +0.0046 | -0.0015 | -6% | -0.0858 | [-0.1151, -0.0296] | yes |
| `redimnet_b6` | -0.0456 | +0.0031 | -0.0004 | -7% | -0.0488 | [-0.0795, -0.0159] | yes |
| `redimnet_b6_lm` | -0.0421 | +0.0017 | +0.0031 | -4% | -0.0437 | [-0.0617, -0.0186] | yes |

**Median gain to explain `G` = -0.0648. Median diversity control `S` = +0.0019. Recovery share `S/G` = -0.029**, against a pre-committed threshold of 0.50.

`mixed6` remains better than the maximum-spread neutral set on **14 of 14** encoders by direction, and on **14 of 14** with a Holm-corrected interval excluding zero *and* clearing the null band.

## What this changes

**Nothing in the F1 claim, and that is now measured rather than assumed.** Pushing a neutral-only enrollment set to maximum spread — per encoder, in its own space, the best case available to it — raised dispersion by +17% and moved pooled expressive EER by +0.0019, i.e. **nothing**: a recovery share of -3% against a pre-committed bar of 50%. `mixed6` stays ahead of the max-spread arm on 14 of 14 encoders with Holm-corrected intervals that also clear the null band.

The `neutral_tight` bracket closes it: dispersion was moved in **both** directions across a range of roughly 0.21–0.49, and EER did not follow it either way. **Within-neutral acoustic spread does not substitute for coverage across vocal states.**

⚠️ **The declared limit of this control fires, and it bounds the claim.** `mixed6` is more dispersed than ANY neutral-only set can be, on 14 of 14 encoders. So dispersion and composition remain confounded **at the level `mixed6` operates at**; what is established is narrower — *within the range a neutral-only set can reach, dispersion does nothing.*

**Two independent findings close the remaining gap, and neither is a dispersion story:**

1. On **5 of 14** encoders the max-spread neutral arm is *at least as dispersed* as a typical single-state expressive arm. It delivers ≈0; the single-state arm delivers its column of F2. Matched on dispersion, composition still wins.
2. The **E1 transfer matrix** refutes generic diversity directly. A single-state arm is far more dispersed than `neutral` relative to the test material, yet it *harms* the conditions it does not match (off-diagonal median +0.0099). If dispersion per se were the mechanism, that number would be negative.

## Limits of this control

1. **Selection uses the same embedding that scores the trial.** That is why both extremes are run: `neutral_tight` is the bracket, and dispersion is chosen per encoder in its own space so the diversity hypothesis gets its best case rather than a strawman.
2. **The neutral pool is 40 clips.** How far dispersion can be pushed is bounded by what is in it, and the table above reports what was achieved rather than assuming the manipulation worked.
3. **This is a post-hoc control.** It tests a confound in a result already seen. It is not a confirmatory family and carries no Holm-corrected claim beyond the `mixed6` − `spread` column.
