# ENROLLMENT SETS — Experiment D

Built by `build_enroll_d.py` under `PROTOCOL_D.md`, which was frozen first.
Metadata only: no embedding was read and no score computed to produce this.

`N = 18` clips per arm per speaker · band 1.8–3.2 s · tolerance ±0.5 s · seed 20260829.

## D-DUR compliance — the table a reader checks instead of trusting prose

`dev` is |total − M_s|. `KS` is the two-sample Kolmogorov–Smirnov statistic against this speaker's neutral-only arm; the conservative reporting trigger is **0.34** and the true 95% critical value at n=m=18 is 0.453 (PROTOCOL_D amendment 1).

| speaker | arm | n | total s | M_s | dev s | mean s | KS vs neutral | flag |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Chrisa | `neutral` | 18 | 36.62 | 36.3 | 0.322 | 2.035 | 0.000 |  |
| Chrisa | `mixed6` | 18 | 35.81 | 36.3 | 0.487 | 1.990 | 0.222 |  |
| Chrisa | `only_Angry` | 18 | 36.05 | 36.3 | 0.247 | 2.003 | 0.444 | SHAPE MISMATCH |
| Chrisa | `only_Happy` | 18 | 36.51 | 36.3 | 0.214 | 2.029 | 0.222 |  |
| Chrisa | `only_Scared` | 18 | 36.72 | 36.3 | 0.418 | 2.040 | 0.167 |  |
| Chrisa | `only_Shouting` | 18 | 36.73 | 36.3 | 0.426 | 2.040 | 0.167 |  |
| Chrisa | `only_Whisper` | 18 | 36.66 | 36.3 | 0.356 | 2.036 | 0.167 |  |
| Elena | `neutral` | 18 | 38.58 | 39.0 | 0.421 | 2.143 | 0.000 |  |
| Elena | `mixed6` | 18 | 38.99 | 39.0 | 0.007 | 2.166 | 0.222 |  |
| Elena | `only_Angry` | 18 | 39.12 | 39.0 | 0.115 | 2.173 | 0.167 |  |
| Elena | `only_Happy` | 18 | 38.63 | 39.0 | 0.371 | 2.146 | 0.167 |  |
| Elena | `only_Scared` | 18 | 38.67 | 39.0 | 0.327 | 2.149 | 0.167 |  |
| Elena | `only_Shouting` | 18 | 38.95 | 39.0 | 0.047 | 2.164 | 0.167 |  |
| Elena | `only_Whisper` | 18 | 38.55 | 39.0 | 0.450 | 2.142 | 0.222 |  |
| Fotis | `neutral` | 18 | 37.91 | 37.8 | 0.110 | 2.106 | 0.000 |  |
| Fotis | `mixed6` | 18 | 37.91 | 37.8 | 0.108 | 2.106 | 0.111 |  |
| Fotis | `only_Angry` | 18 | 37.91 | 37.8 | 0.110 | 2.106 | 0.222 |  |
| Fotis | `only_Happy` | 18 | 37.91 | 37.8 | 0.113 | 2.106 | 0.278 |  |
| Fotis | `only_Scared` | 18 | 38.17 | 37.8 | 0.372 | 2.121 | 0.278 |  |
| Fotis | `only_Shouting` | 18 | 37.74 | 37.8 | 0.063 | 2.096 | 0.222 |  |
| Fotis | `only_Whisper` | 18 | 38.23 | 37.8 | 0.434 | 2.124 | 0.222 |  |
| Gianna | `neutral` | 18 | 39.58 | 39.3 | 0.278 | 2.199 | 0.000 |  |
| Gianna | `mixed6` | 18 | 39.02 | 39.3 | 0.277 | 2.168 | 0.167 |  |
| Gianna | `only_Angry` | 18 | 39.58 | 39.3 | 0.280 | 2.199 | 0.167 |  |
| Gianna | `only_Happy` | 18 | 39.02 | 39.3 | 0.283 | 2.168 | 0.222 |  |
| Gianna | `only_Scared` | 18 | 39.06 | 39.3 | 0.236 | 2.170 | 0.222 |  |
| Gianna | `only_Shouting` | 18 | 39.70 | 39.3 | 0.395 | 2.205 | 0.111 |  |
| Gianna | `only_Whisper` | 18 | 38.88 | 39.3 | 0.422 | 2.160 | 0.167 |  |
| Giouli | `neutral` | 18 | 39.43 | 39.4 | 0.031 | 2.191 | 0.000 |  |
| Giouli | `mixed6` | 18 | 39.75 | 39.4 | 0.354 | 2.209 | 0.278 |  |
| Giouli | `only_Angry` | 18 | 39.15 | 39.4 | 0.246 | 2.175 | 0.333 |  |
| Giouli | `only_Happy` | 18 | 39.77 | 39.4 | 0.371 | 2.209 | 0.333 |  |
| Giouli | `only_Scared` | 18 | 39.55 | 39.4 | 0.155 | 2.197 | 0.278 |  |
| Giouli | `only_Shouting` | 18 | 39.87 | 39.4 | 0.468 | 2.215 | 0.278 |  |
| Giouli | `only_Whisper` | 18 | 39.66 | 39.4 | 0.256 | 2.203 | 0.333 |  |
| Irini | `neutral` | 18 | 36.94 | 37.0 | 0.062 | 2.052 | 0.000 |  |
| Irini | `mixed6` | 18 | 36.88 | 37.0 | 0.116 | 2.049 | 0.222 |  |
| Irini | `only_Angry` | 18 | 37.13 | 37.0 | 0.125 | 2.063 | 0.444 | SHAPE MISMATCH |
| Irini | `only_Happy` | 18 | 37.06 | 37.0 | 0.060 | 2.059 | 0.278 |  |
| Irini | `only_Scared` | 18 | 37.06 | 37.0 | 0.065 | 2.059 | 0.222 |  |
| Irini | `only_Shouting` | 18 | 37.48 | 37.0 | 0.481 | 2.082 | 0.333 |  |
| Irini | `only_Whisper` | 18 | 37.43 | 37.0 | 0.431 | 2.080 | 0.389 | SHAPE MISMATCH |
| Pan | `neutral` | 18 | 41.68 | 41.4 | 0.279 | 2.315 | 0.000 |  |
| Pan | `mixed6` | 18 | 41.37 | 41.4 | 0.027 | 2.299 | 0.222 |  |
| Pan | `only_Angry` | 18 | 41.02 | 41.4 | 0.384 | 2.279 | 0.222 |  |
| Pan | `only_Happy` | 18 | 41.15 | 41.4 | 0.254 | 2.286 | 0.222 |  |
| Pan | `only_Scared` | 18 | 41.46 | 41.4 | 0.057 | 2.303 | 0.222 |  |
| Pan | `only_Shouting` | 18 | 41.70 | 41.4 | 0.300 | 2.317 | 0.278 |  |
| Pan | `only_Whisper` | 18 | 41.83 | 41.4 | 0.431 | 2.324 | 0.278 |  |
| Synovia | `neutral` | 18 | 36.97 | 37.2 | 0.234 | 2.054 | 0.000 |  |
| Synovia | `mixed6` | 18 | 36.83 | 37.2 | 0.374 | 2.046 | 0.278 |  |
| Synovia | `only_Angry` | 18 | 37.69 | 37.2 | 0.491 | 2.094 | 0.278 |  |
| Synovia | `only_Happy` | 18 | 37.68 | 37.2 | 0.477 | 2.093 | 0.222 |  |
| Synovia | `only_Scared` | 18 | 37.19 | 37.2 | 0.011 | 2.066 | 0.278 |  |
| Synovia | `only_Shouting` | 18 | 37.62 | 37.2 | 0.420 | 2.090 | 0.278 |  |
| Synovia | `only_Whisper` | 18 | 37.69 | 37.2 | 0.487 | 2.094 | 0.278 |  |

**Worst minutes deviation across all 56 speaker-arms: 0.491 s** against a ±0.5 s tolerance. **3 shape mismatches** at the conservative trigger 0.34.

## Test-side duration balancing (PROTOCOL_D section 7.3)

Withdrawing donors under a total-duration constraint can bias what is left behind — a confound this protocol would have created itself. The 16 kept per expressive cell are chosen so the mean test duration is equal across the five expressive conditions to within ±0.1 s where attainable.

| speaker | target mean s | worst deviation s | window |
|---|---:|---:|---|
| Chrisa | 2.046 | 0.096 | **EMPTY — deviation reported as-is** |
| Elena | 2.184 | 0.099 | attainable |
| Fotis | 2.116 | 0.098 | attainable |
| Gianna | 2.165 | 0.097 | attainable |
| Giouli | 2.209 | 0.067 | attainable |
| Irini | 2.034 | 0.090 | attainable |
| Pan | 2.322 | 0.244 | **EMPTY — deviation reported as-is** |
| Synovia | 2.219 | 0.100 | **EMPTY — deviation reported as-is** |

## Phrase overlap (PROTOCOL_D section 7.6, C2)

The corpus is parallel, so a hard enrollment/test phrase-disjointness rule is unsatisfiable — measured before freezing. The rate is therefore reported per arm, and a >5 percentage-point spread between arms is a residual confound.

| arm | share of trials whose phrase is also in that arm's enrollment |
|---|---:|
| `neutral` | 4.9% |
| `mixed6` | 3.8% |
| `only_Angry` | 4.5% |
| `only_Happy` | 4.3% |
| `only_Scared` | 3.5% |
| `only_Shouting` | 1.7% |
| `only_Whisper` | 2.3% |

**Spread across arms: 3.2 percentage points** (> 5 pp is reported as a residual confound in `RESULTS_D.md`).

Phrase-clean subset — trials whose phrase appears in **no** arm's enrollment for the enrolled speaker: **2948 of 3616** (81.5%). This is the C2 sensitivity subset.

## Trial subset

- genuine: **928** — 16 per speaker per expressive condition, 36 per speaker on held-out neutral
- impostor: **2688** — all analysis-A impostor trials, unchanged
- total per arm: **3616**, scored under 7 arms × 14 encoders

`trials.jsonl`, `enrollment.json` and `scores.csv` were opened read-only and are unchanged on disk.
