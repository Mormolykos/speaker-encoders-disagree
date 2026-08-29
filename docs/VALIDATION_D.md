# VALIDATION — Experiment D

Written by `validate_d.py` under `PROTOCOL_D.md` §8, **before any arm was scored**. Hard gates abort the experiment; calibration checks are reported whatever they show.

Statistical primitives lifted verbatim from `integrity_pass.py` (sha256[:16] `e1d208e20025109e`): `Cell`, `eer_w`, `pct_ci`, `boot_p`, `holm`. The vertex bootstrap is not re-implemented here.

## Hard gates

| check | what it proves | result | verdict |
|---|---|---|---|
| **V0** | the score is a true cosine, not a cosine times a length | max |‖e‖−1| = 1.79e-07 | **PASS** |
| **V1** | this thread reproduces Experiment A's instrument exactly | max |Δscore| = 5.83e-07, max |ΔEER| = 0.00e+00 | **PASS** |
| **V2** | the bootstrap's estimator equals spkproof's reference | eer_exact vs reference 0.00e+00 at unit weights; the two tie-break rules differ by up to **0.0039** under weighted draws; agrees with eer_w on A's data to 0.00e+00 | **PASS** |
| **V4** | zero enrollment leakage in any arm | 0 leakage, 0 excluded-clip violations | **PASS** |
| **V5** | all 14 encoders saw the same clips at the same indices | 0 missing, 0 failed | **PASS** |

## V3 — dose curve: what a second of enrollment audio is worth

Neutral-only enrollment at three sizes, each minutes-matched proportionally. This is what converts the recorded duration trap from a warning into a bound.

| encoder | N=6 (13 s) | N=12 (26 s) | N=18 (38 s) | ΔEER per second |
|---|---:|---:|---:|---:|
| `campplus` | 0.2358 | 0.2281 | 0.2360 | +0.00001 |
| `ecapa` | 0.1358 | 0.1408 | 0.1515 | +0.00061 |
| `redimnet2_b6` | 0.0988 | 0.0890 | 0.0921 | -0.00026 |
| `redimnet_M_vb2` | 0.0594 | 0.0575 | 0.0610 | +0.00007 |
| `redimnet_M_vb2_ptn` | 0.0515 | 0.0452 | 0.0483 | -0.00012 |
| `redimnet_S_vb2` | 0.0810 | 0.0781 | 0.0813 | +0.00001 |
| `redimnet_S_vb2_ptn` | 0.0779 | 0.0688 | 0.0733 | -0.00018 |
| `redimnet_b2` | 0.1375 | 0.1327 | 0.1358 | -0.00007 |
| `redimnet_b3` | 0.1012 | 0.1029 | 0.1031 | +0.00007 |
| `redimnet_b3_ptn` | 0.1108 | 0.1077 | 0.1125 | +0.00006 |
| `redimnet_b5` | 0.1125 | 0.0956 | 0.0906 | -0.00085 |
| `redimnet_b5_ptn` | 0.1187 | 0.1094 | 0.1000 | -0.00073 |
| `redimnet_b6` | 0.0733 | 0.0702 | 0.0642 | -0.00036 |
| `redimnet_b6_lm` | 0.0733 | 0.0608 | 0.0560 | -0.00068 |

**Median |slope| = 0.00015 EER per second.** The frozen D-DUR tolerance is ±0.5 s, so the **residual-mismatch bound is 0.00008 EER** — the largest movement that tolerance could produce. Any claimed effect must be large against this number.

## V6 — null band: EER movement from the clip draw alone

Two **disjoint** neutral-only sets of 18, matched to each other within ±0.5 s, redrawn **200** times (PROTOCOL_D amendment 2). Composition is held constant, so everything below is noise.

| speaker | T_s (s) | M_s (s) | offset |
|---|---:|---:|---:|
| Chrisa | 38.0 | 36.3 | 1.67 |
| Elena | 38.9 | 39.0 | 0.10 |
| Fotis | 37.7 | 37.8 | 0.10 |
| Gianna | 38.9 | 39.3 | 0.44 |
| Giouli | 39.3 | 39.4 | 0.13 |
| Irini | 38.2 | 37.0 | 1.17 |
| Pan | 40.3 | 41.4 | 1.10 |
| Synovia | 36.5 | 37.2 | 0.74 |

Worst offset 1.67 s, which the V3 slope bounds at 0.00025 EER.

**95th percentile of |ΔEER| under a pure re-draw. An arm difference below the relevant cell is NOT interpretable as a composition effect, whatever its bootstrap interval says.**

| encoder | expressive | NeutralHeldout | Angry | Happy | Scared | Shouting | Whisper |
|---|---:|---:|---:|---:|---:|---:|---:|
| `campplus` | 0.0200 | 0.0109 | 0.0316 | 0.0167 | 0.0301 | 0.0254 | 0.0242 |
| `ecapa` | 0.0156 | 0.0029 | 0.0374 | 0.0240 | 0.0229 | 0.0240 | 0.0240 |
| `redimnet2_b6` | 0.0108 | 0.0000 | 0.0084 | 0.0084 | 0.0156 | 0.0229 | 0.0168 |
| `redimnet_M_vb2` | 0.0094 | 0.0000 | 0.0167 | 0.0156 | 0.0146 | 0.0145 | 0.0156 |
| `redimnet_M_vb2_ptn` | 0.0067 | 0.0000 | 0.0073 | 0.0167 | 0.0097 | 0.0167 | 0.0156 |
| `redimnet_S_vb2` | 0.0092 | 0.0000 | 0.0167 | 0.0156 | 0.0167 | 0.0156 | 0.0229 |
| `redimnet_S_vb2_ptn` | 0.0094 | 0.0000 | 0.0084 | 0.0145 | 0.0167 | 0.0229 | 0.0156 |
| `redimnet_b2` | 0.0113 | 0.0040 | 0.0229 | 0.0156 | 0.0073 | 0.0290 | 0.0168 |
| `redimnet_b3` | 0.0121 | 0.0000 | 0.0156 | 0.0168 | 0.0156 | 0.0251 | 0.0240 |
| `redimnet_b3_ptn` | 0.0123 | 0.0000 | 0.0167 | 0.0084 | 0.0156 | 0.0218 | 0.0145 |
| `redimnet_b5` | 0.0111 | 0.0000 | 0.0240 | 0.0253 | 0.0229 | 0.0240 | 0.0229 |
| `redimnet_b5_ptn` | 0.0137 | 0.0040 | 0.0240 | 0.0240 | 0.0156 | 0.0229 | 0.0167 |
| `redimnet_b6` | 0.0096 | 0.0000 | 0.0146 | 0.0156 | 0.0156 | 0.0156 | 0.0156 |
| `redimnet_b6_lm` | 0.0096 | 0.0000 | 0.0156 | 0.0168 | 0.0156 | 0.0156 | 0.0095 |

## Verdict

**All hard gates pass.** `score_d.py` and `analyze_d.py` are unblocked. The null band above is binding on interpretation and is carried into `RESULTS_D.md` beside every comparison.
