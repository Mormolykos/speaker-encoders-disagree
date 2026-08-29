# Final statistical integrity pass

**2026-08-28. Run: `integrity_pass.py` → `integrity_pass.log`, `INTEGRITY_RUN.md`.**

No new data. No encoder ran. No trial definition changed. This is a re-analysis
of the frozen 11,935-trial manifest, fixing the three defects `AUDIT.md` §3–4
recorded and measuring how much each one mattered.

B = 20,000 bootstrap draws (up from 3,000), seed 20260828, family-wise α = 0.05.

**Estimator self-check first:** the weighted EER used throughout agrees with
`spkproof.panel.equal_error_rate` to **0.00e+00** at unit weights, on all 14
encoders. Both resampling schemes reduce to the same estimator when every
speaker is drawn exactly once, as they must.

---

## Item 1 — the resampling unit

### What was wrong

`analyze_final.py: paired_diff_ci` resampled **enroll speakers**. But
`audit_integrity.log` item 7 shows each of the 8 speakers also appears as an
impostor under the 7 *other* enroll speakers. Dropping a speaker from a resample
removed them as an enrollee and **left them in as an impostor**. The resampling
unit was not the independent unit.

### What the correct unit is

The trial list is a directed graph on 8 speakers: genuine trials are the
self-loops, impostor trials are the 56 ordered edges. The independent unit is the
**speaker**, who sits on both sides. The correct resample is the **vertex
bootstrap** (Snijders & Borgatti 1999): draw the 8 vertices with replacement,
take the induced sub-multigraph. Speaker *s* drawn *m<sub>s</sub>* times
contributes their genuine trials with weight *m<sub>s</sub>* and the impostor
edge (*e*→*t*) with weight *m<sub>e</sub>·m<sub>t</sub>*. **A speaker not drawn
contributes nothing on either side** — the property the old scheme lacked.

Both schemes were run on **identical draws**, so every difference below is the
scheme and not bootstrap noise.

### Answer: the old intervals were OPTIMISTIC, not invalid — and the damage is confined to the marginals

**Marginal intervals were too narrow.** Corrected-to-old width ratio: median
**1.11**, max **1.58**. The inflation is largest exactly where the audit
predicted — the lowest-error encoders, whose EER rests on a handful of errors:

| encoder | EER | old 95% CI | corrected 95% CI | width ratio |
|---|---|---|---|---|
| redimnet_M_vb2_ptn | 0.047 | [0.024, 0.071] | **[0.017, 0.090]** | **1.58** |
| redimnet_M_vb2 | 0.058 | [0.031, 0.086] | [0.023, 0.101] | 1.40 |
| redimnet_b6 | 0.067 | [0.034, 0.094] | [0.028, 0.110] | 1.37 |
| campplus | 0.233 | [0.172, 0.279] | [0.178, 0.280] | 0.96 |

**Paired differences were essentially unaffected.** Over the 13 leader
comparisons the width ratio is median **0.98** (0.70–1.36) — no systematic
direction. The reason is mechanical and worth stating in the paper: both
encoders in a pair score the *same* shared impostor clips, so the dependence
largely **cancels in the difference**. This is a second, independent argument
for the paired design, and it means the defect did not invalidate the analysis.

**But it cost two calls, both at the top of the table:**

| vs the leader | ΔEER | old 95% CI | corrected 95% CI | change |
|---|---|---|---|---|
| redimnet_b6_lm | +0.017 | [+0.001, +0.029] | **[−0.005, +0.033]** | **LOST** |
| redimnet_b6 | +0.020 | [+0.004, +0.033] | **[−0.003, +0.037]** | **LOST** |
| the other 11 | — | — | — | unchanged |

The old scheme's numbers reproduce `RESULTS_FINAL.md` exactly at B = 20,000
(b6-lm [+0.001, +0.029] in both), so the two flips are the resampling unit
alone, not the extra draws.

**Consequence:** the paper's claim that the 4.81 M model beats the two 15.02 M
models is **withdrawn**. Everything else in the paired analysis stands.

**All intervals below use the corrected scheme.**

---

## Item 2 — multiple comparisons

Families declared before testing:

| family | contents | n | pre-registered? |
|---|---|---|---|
| **Confirmatory** | all pairwise encoder comparisons (H1, `PROTOCOL_A` §3) | **91** | yes |
| **E1 exploratory** | corpus at matched size / regime | 6 | no |
| **E2 exploratory** | pretrain-only vs fine-tuned | 5 | no |
| descriptive | 14 marginal intervals | 14 | carry no claim |

The confirmatory family is **all 91 pairs, not the 13 reported**. Reporting a
subset of a pairwise family and correcting only that subset understates the
multiplicity. Holm-Bonferroni step-down inside each family at family-wise 0.05.

| family | survive | uncorrected would be |
|---|---|---|
| Confirmatory (91) | **29** | 59 |
| E1 (6) | **3** | 4 |
| E2 (5) | **0** | 1 |

The bootstrap p-value floor at B = 20,000 is 1×10⁻⁴, below Holm's most stringent
threshold here (0.05/91 = 5.5×10⁻⁴), so B is sufficient and no comparison is
limited by resolution.

**H1 is confirmed and it does not depend on the correction:** 29 of 91 pairwise
comparisons survive family-wise control. The pre-registered falsification in
`PROTOCOL_A` §15 — all encoders equivalent — did not fire.

---

## Item 3 — winner's curse

`redimnet_M_vb2_ptn` was selected *because* it had the lowest observed error, then
tested against all 13 others. Two independent checks:

**Selection is stable.** Re-running the argmin selection inside every bootstrap
draw, the observed leader is selected in **89.4%** of draws (next: b6-lm 5.6%,
b6 3.3%, M/ft_mix 1.6%). Leave-one-speaker-out, dropping each speaker from both
sides: **it is the leader in all 8 refits** (EER 0.035–0.056).

**Its margin is not.** After correction it is distinguishable from only **7 of
13**:

| distinguishable (Holm-survives) | not distinguishable |
|---|---|
| redimnet_S_vb2, redimnet_b3, redimnet_b3_ptn, redimnet_b5_ptn, redimnet_b2, ecapa, campplus | redimnet_M_vb2, redimnet_b6_lm, redimnet_b6, redimnet_S_vb2_ptn, redimnet_b5, redimnet2_b6 |

**Defensible wording:** *the lowest observed error, and the argmin in 89% of
speaker resamples and in all eight leave-one-speaker-out refits; after correction
for multiplicity it is separated from seven of the thirteen other encoders, and is
not separated from the other six.*

The identity of the leader is robust. The size of its lead over its near
neighbours is not.

---

## Item 4 — the two regime-matched corpus comparisons

Both survive, and they are the strongest exploratory results in the work:

| pair | ΔEER | corrected 95% CI | Bonferroni-level CI | p | Holm |
|---|---|---|---|---|---|
| 3.15 M vb2/ptn vs 3.23 M vox2/ptn | −0.037 | [−0.067, −0.013] | [−0.085, −0.003] | 0.0045 | **survives** |
| 4.81 M vb2/ptn vs 5.07 M vox2/ptn | −0.086 | [−0.119, −0.040] | [−0.135, −0.030] | 0.0001 | **survives** |
| 4.81 M vb2+ vs 5.07 M vox2/ptn | −0.075 | [−0.110, −0.035] | [−0.125, −0.025] | 0.0001 | **survives** |
| 3.15 M vb2/ptn vs 3.23 M vox2/ft | −0.024 | [−0.060, −0.001] | [−0.078, +0.007] | 0.0383 | no |
| cross-size 3.15 M vb2/ptn vs **7.66 M** vox2/ptn | −0.025 | [−0.043, −0.004] | [−0.052, +0.007] | 0.0303 | no |
| 3.15 M vb2+ vs 3.23 M vox2/ft | −0.018 | [−0.053, +0.007] | [−0.070, +0.016] | 0.2248 | no |

Both regime-matched deltas stay negative when **any single speaker is dropped
from both sides** (−0.029 to −0.044; −0.069 to −0.099).

### What they establish

*At matched parameter count and matched training regime, on this corpus and these
eight speakers, the checkpoints pre-trained on the larger-speaker-count corpus
have lower equal error rate under expressive phonation.*

### What stays confounded — and it is not fixable here

**Architecture is fully confounded with corpus.** Every VoxBlink2 checkpoint is
M or S; every VoxCeleb2 checkpoint is b-series or ReDimNet2. **No released
checkpoint crosses the two families.** "VoxBlink2 data helps" and "the M/S
architecture family is better under phonation" are **equally consistent with
every number above**, and nothing in this data separates them. Resolving it
requires training, which is a different project.

Also unresolved: third-party training recipes, unknown augmentation, and the
observational nature of checkpoint selection. **No causal claim is licensed.**

### What must be removed

The cross-size claim — a 3.15 M VoxBlink2 model beating a VoxCeleb2 model 2.4×
its size — **does not survive correction** (Bonferroni CI [−0.052, +0.007]). It
is currently in the abstract. It must come out or be relabelled suggestive.

---

## Item 5 — CAMPPlus

**13 of 13 comparisons survive Holm correction within the 91-comparison family.**
Range +0.087 [+0.064, +0.127] against ECAPA to +0.185 [+0.150, +0.215] against
the leader. It is also the highest-error encoder for **every one of the 8
speakers** and **every one of the 6 conditions**, without exception.

This is the most robust finding in the project. It survives the corrected
resampling, family-wise correction, per-speaker disaggregation and per-condition
disaggregation.

**Keep it strictly separate from any claim about Chatterbox.** What is measured
is the encoder, in isolation, on this corpus. That Chatterbox conditions on
CAMPPlus is a **verified fact about the code** (`s3gen.pt speaker_encoder`, 937
keys loaded), not a measurement. Whether that costs Chatterbox anything is
`PROTOCOL_C`, which has not been run. The paper may state both facts adjacently;
it may not join them into a claim about TTS output quality.

---

## Item 6 — parameter count and benchmark rank

**Spearman ρ(parameters, expressive EER) = +0.135 over 14 encoders** — no
ordering, and if anything the wrong sign. The 20.80 M model ranks 13/14; the
12.39 M model holding the best published VoxCeleb1-O figure in the panel ranks
8/14; a 4.81 M model ranks 1/14.

**Defensible as stated** — these are observed ranks and a descriptive
correlation, not an inference — provided the wording stays associational and
scoped: *within this panel, on this corpus, neither parameter count nor published
VoxCeleb1-O position orders expressive robustness.* No interval is claimed and
none should be.

⚠ The per-model published Vox1-O figures quoted in `PAPER_DRAFT` §4 and §5.1b
(0.29%, 0.40%, 0.57%, 0.835%, 1.319%) are **third-party numbers carried over from
model cards and must each be re-verified against their source before
submission.** They are not measured here.

---

## Item 7 — claim table

| # | CLAIM | EFFECT | CI (corrected) | AFTER CORRECTION | STATUS | EXACT DEFENSIBLE WORDING |
|---|---|---|---|---|---|---|
| 1 | Encoders differ materially under expressive phonation (H1, pre-registered) | EER 0.047–0.233, 5.0× | — | 29/91 pairs survive Holm | **ESTABLISHED** | "Encoder choice changes the equal error rate several-fold on identical trials; 29 of 91 pairwise comparisons survive family-wise correction." |
| 2 | CAMPPlus has the highest error of the 14 | +0.087 to +0.185 | [+0.064, +0.127] … [+0.150, +0.215] | 13/13 survive | **ESTABLISHED** | "CAMPPlus has the highest error of the fourteen encoders, for every speaker and every condition; all thirteen comparisons survive family-wise correction." |
| 3 | The 4.81 M model has lower error than all 13 others | +0.011 to +0.185 | see item 3 | 7/13 survive | **WITHDRAWN as stated** | "It has the lowest observed error, is the argmin in 89% of speaker resamples and in all eight leave-one-speaker-out refits, and is separated from seven of the thirteen others after correction." |
| 4 | The 4.81 M model beats the two 15.02 M models | +0.017, +0.020 | [−0.005, +0.033], [−0.003, +0.037] | fails uncorrected | **WITHDRAWN** | Remove. Under the correct resampling unit both intervals include zero. |
| 5 | At matched size and regime, the larger-speaker-count corpus has lower error | −0.037, −0.086 | [−0.067, −0.013], [−0.119, −0.040] | both survive Holm and Bonferroni | **ESTABLISHED (exploratory, confounded)** | "In both available comparisons that hold parameter count and training regime approximately constant, the checkpoint pre-trained on the larger-speaker-count corpus has lower error. Architecture family covaries with corpus across all released checkpoints, so this does not separate data from architecture." |
| 6 | A 3.15 M model beats a VoxCeleb2 model 2.4× its size | −0.025 | [−0.043, −0.004] | does not survive | **SUGGESTIVE** | "Suggestive; does not survive correction within its family." |
| 7 | Parameter count does not order expressive robustness | ρ = +0.135 | — | descriptive | **DESCRIPTIVE ONLY** | "Within this panel, parameter count does not order expressive robustness (Spearman ρ = +0.135, n = 14)." |
| 8 | Published VoxCeleb1-O rank does not transfer | 20.8 M → 13/14; best-published → 8/14 | — | descriptive | **DESCRIPTIVE ONLY** | "The panel's ordering here does not follow its published VoxCeleb1-O ordering." Published figures require source verification. |
| 9 | Fine-tuning costs expressive robustness | −0.011 to +0.012 | all include 0 after correction | **0/5 survive** | **WITHDRAWN** | "No claim about fine-tuning and expressive robustness is supported: the direction reverses with pre-training corpus and none of the five comparisons survives correction." |
| 10 | Duration does not explain the condition effect (H2) | A and B agree in direction and ordering | — | pre-registered | **ESTABLISHED** | Keep. The §15 disagreement clause did not fire. |
| 11 | Spectral denoising does not materially change the measurement (H4) | \|ΔEER\| ≤ 0.039 over 10,765 twinned trials | — | pre-registered negative | **ESTABLISHED** | Keep, as a pre-registered negative. |
| 12 | Cross-language drift is content sensitivity, not physiology | human 0.070–0.089 vs synthetic 0.043–0.090, 4/5 encoders | — | n = 1 human, 1 synthetic | **SUGGESTIVE** | "Directionally consistent across encoders, from a single human and a single synthetic voice." |
| 13 | Identity survives a language change | 0.458 vs 0.034 | — | 2 speakers | **DESCRIPTIVE ONLY** | Keep, scoped to two speakers, never generalised. |
| 14 | Shouting is the hardest condition | see per-condition table | — | no interval on the interaction | **DESCRIPTIVE ONLY** | "Shouting is the worst condition for the weaker encoders; for the stronger ones it is level with whisper and fear." |
| 15 | The leader is lowest in all five expressive conditions | per-condition table | — | descriptive | **DESCRIPTIVE ONLY** | "An M-series checkpoint has the lowest observed error in all five expressive conditions." |

---

## Item 8 — exact sentences to change in `PAPER_DRAFT.md`

Applied in the same pass; listed here so the change is auditable.

| § | current | replacement |
|---|---|---|
| Abstract | "A 4.81 M-parameter model has lower error than every other encoder tested, all thirteen paired intervals excluding zero — including against models three times its size and against the model with the best published VoxCeleb figure in the panel." | "A 4.81 M-parameter model has the lowest observed error and is the argmin in 89% of speaker resamples, but after correction for multiplicity it is separated from only seven of the thirteen other encoders, and **not** from the two models three times its size." |
| Abstract | "…and a 3.15 M such model outperforms a VoxCeleb2 model 2.4 times its size." | delete (does not survive correction) |
| Abstract | "…resampling speakers rather than trials." | "…resampling speakers rather than trials, rebuilding both the genuine and the impostor side of every draw so that a speaker excluded from a resample contributes to neither." |
| Abstract | — | add: eight speakers, private corpus, architecture fully confounded with corpus |
| §3 | "Metrics are EER and d′ with 95% bootstrap intervals stratified by speaker." | full statistical-procedure paragraph: vertex bootstrap, B = 20,000, declared families, Holm |
| §4 | "Seven, spanning 4.8–20.8 M parameters" + 7-row table | "Fourteen, spanning 3.15–20.8 M parameters" + 14-row table |
| §5.1a | "All eleven paired comparisons against ReDimNet-M/ptn exclude zero" | "Thirteen paired comparisons; six survive family-wise correction" |
| §5.1a | "All eleven paired comparisons involving CAMPPlus establish it…" | "All **thirteen**… and all thirteen survive family-wise correction" |
| §5.1a | "Its advantage over the 15.02 M models is established (+0.017 …; +0.020 …)" | delete; replace with the withdrawal |
| §5.1b | "The 20.8 M model places eleventh of twelve." | "thirteenth of fourteen" |
| §5.1b | "Five of six establish in favour of the larger-speaker-count corpus, including a cross-size comparison…" | "Three of six survive correction. The cross-size comparison does not." |
| §5.1b | "architecture family still covaries with corpus" | "**no released checkpoint crosses the two families**, so 'VoxBlink2 data' and 'the M/S architecture family' are equally consistent with every number here" |
| §5.1c | table showing VoxBlink2 M as "established" | "none of the five survives correction" |
| §5.1d | "It is the single lowest of all twelve" | "of all fourteen" |
| §7 | limitations paragraph | add speaker dependence, multiplicity, post-hoc selection, and the two withdrawn calls |

---

## Final verdict

### (A) What can be published confidently

1. **H1: encoder choice changes the answer.** Pre-registered, 29/91 survive
   family-wise correction, 5× spread on identical audio.
2. **CAMPPlus is the highest-error encoder of the fourteen.** 13/13 survive
   correction, every speaker, every condition. Lead with this.
3. **Neither parameter count nor published VoxCeleb1-O rank orders the panel.**
   Descriptive, unambiguous, ρ = +0.135.
4. **The two regime-matched corpus comparisons**, stated as an association with
   the architecture confound named in the same sentence.
5. **H4 falsified:** denoising does not materially change the measurement, and
   whisper is among the least affected. A clean pre-registered negative.
6. **All six prior retractions, plus the two new withdrawals below.** These are
   the most credible content in the document.

### (B) What must be removed

- "lower error than every other encoder tested" → **withdrawn**, becomes "lowest
  observed error".
- "beats the two 15.02 M models" → **withdrawn**; both intervals include zero
  under the correct resampling unit.
- "a 3.15 M model outperforms a VoxCeleb2 model 2.4× its size" → **out of the
  abstract**; suggestive only.
- "Five of six establish" → **three of six**.
- Any residual implication that fine-tuning costs expressive robustness — 0/5.
- The stale seven-encoder framing in §4 and §5.1.

### (C) Limitations that belong in the ABSTRACT, not §7

Four, and they are load-bearing:

1. **Eight speakers.** Every claim is scoped to eight people.
2. **A private corpus.** No external party can reproduce any number here.
3. **Architecture is fully confounded with training corpus** — no released
   checkpoint crosses the families.
4. **Enrollment and test share a recording session**, so absolute error rates
   are optimistic and are not comparable to public benchmark figures. Only
   relative statements between encoders on identical trials are licensed.

### (D) Is further measurement necessary?

**No — and it cannot help.** The two binding constraints are the eight speakers
(the corpus holds no more with all six conditions) and the architecture/corpus
confound (no released checkpoint crosses the families; separating them requires
training). Neither is a measurement problem. Every defect the audit raised has
now been fixed in analysis, and the fixes changed conclusions in the direction
of fewer claims, not more.

**Write the paper.**
