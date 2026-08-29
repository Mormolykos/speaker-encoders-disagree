# Speaker encoders disagree about who you are when you shout

**Panagiotis Gkilis** · BedVibe Studios
Technical report, 2026-08-28. Measurements frozen. Statistics revised after a
full integrity pass (`INTEGRITY_PASS.md`); two claims from the previous draft are
withdrawn in §5.1a and §5.1b.

---

## Abstract

Speaker-verification systems are evaluated almost entirely on modal speech. When
a legitimate speaker whispers, shouts or is emotionally aroused their embedding
moves, and the field has measured that for whispered speech only. We benchmark
**fourteen** speaker encoders — 3.15 M to 20.8 M parameters, three architecture
families, two pre-training corpora, and both pretrain-only and fine-tuned
checkpoints — on a corpus in which **eight** speakers produce the **same 1,360
sentences** in six phonatory and emotional states, so that content is held
constant while phonation varies. All encoders score 11,935 identical trials,
frozen before any model was loaded, which makes every comparison paired. We
report bootstrap intervals on the *difference* in equal error rate, resampling
**speakers** and rebuilding both the genuine and the impostor side of each draw,
so that a speaker excluded from a resample contributes to neither.

Pooled over five expressive conditions, error rates span **0.047 to 0.233** — a
fivefold range on identical audio — and 29 of the 91 pairwise comparisons survive
family-wise correction. The encoder embedded in a widely used open-source
text-to-speech system has the **highest error of the fourteen, for every speaker
and every condition without exception**; all thirteen of its comparisons survive
correction. Neither parameter count (Spearman ρ = +0.135) nor published
VoxCeleb1-O position orders the panel: the 20.8 M model ranks thirteenth of
fourteen, and the model holding the panel's best published benchmark figure ranks
eighth. A 4.81 M model has the **lowest observed** error and is the argmin in 89%
of speaker resamples and in all eight leave-one-speaker-out refits, but after
correction it is separated from only seven of the thirteen others — **not** from
the two models three times its size, and an earlier draft's claim that it beat
them is withdrawn. Holding parameter count and training regime approximately
constant, both available comparisons favour the checkpoint pre-trained on the
larger-speaker-count corpus (−0.037 and −0.086, both surviving correction). We
also test, and withdraw, a general claim that fine-tuning costs expressive
robustness: the direction reverses with pre-training corpus and none of five
comparisons survives correction. The degradation is not explained by clip
duration — a duration-matched and a phrase-matched analysis agree in direction
and ordering — and spectral denoising does not materially change the measurement,
affecting whispered speech least, contrary to our pre-registered expectation.
Including a **synthetic voice recorded through the identical pipeline** as a null
control, we show that apparent cross-language identity drift is largely encoder
content sensitivity rather than speaker physiology.

**Four limitations bound every claim above.** The corpus has **eight speakers**;
it is **private**, so no external party can reproduce any number here;
**architecture is fully confounded with pre-training corpus**, because no
released checkpoint crosses the two families; and **enrollment and test share a
recording session**, so absolute error rates are optimistic and are not
comparable to public benchmark figures. Only relative statements between
encoders on identical trials are licensed. We release the trial manifest, the
evaluation code, and design checks that detect the confounds that invalidated
our own earlier analyses.

---

## 1. What is new here

**1.1 Phonation other than whisper.** Golebiowska and Syga (arXiv 2604.20229,
2026) benchmark speaker verification under **whispered** speech and report 6.77%
EER baseline on normal-versus-whispered trials. That work covers no other
phonation type. Whisper is therefore treated here as a **calibration condition
with a published external value**, and shouting, anger, fear and happiness are
the open questions.

**1.2 Content is held constant.** In published emotional-speech corpora,
different emotions are carried by different sentences, so an emotion effect is
confounded with a lexical one. Here every speaker produces an identical
1,360-sentence script in every state. An encoder cannot respond to vocabulary
and have it counted as phonation.

**1.3 A synthetic null control.** The corpus contains a text-to-speech voice
recorded through the same pipeline, script and conditions as the human speakers.
This yields an arm in which true within-speaker variation is **exactly zero**:
any drift it exhibits is the instrument, not the speaker. This control overturned
one of our own findings (§5.3).

**1.4 What is not new.** That robustness differs between encoders, that
benchmark rank transfers poorly across domains, and that more training speakers
help, are all established results. The contribution of this report is a
controlled, matched-trial demonstration in a phonation regime the literature has
not covered, plus one narrow practical finding about a deployed encoder (§5.1e).

---

## 2. Corpus

Eight speakers hold all six states (seven from the primary set, one from the
secondary set); nine further identities contribute only to a neutral-cell
analysis reported separately. 1,360 phrases per speaker per state, English
throughout, with a Greek secondary analysis for the two speakers who recorded
both languages. Studio recorded, 48 kHz, rights-cleared with signed talent
contracts.

States: Neutral, Happy, Angry, Scared, Shouting, Whisper.

**Excluded.** One identity is a text-to-speech voice, not a human; it is removed
from all human trials and appears only as the null control of §5.3. One speaker
is excluded from the target set for insufficient in-band material, and the
exclusion is reported rather than back-filled.

**Its value is control, not volume.** Eight speakers cannot characterise
encoders in general. The property that makes the corpus able to ask this question
at all is that the text never changes.

---

## 3. Method

**Enrollment** is neutral-only and held out from all testing — the realistic
deployment case, where a system enrols a calm speaker who later shouts at the
microphone. 40 clips per speaker form a centroid. Genuine trials score a test
clip against its own speaker's neutral centroid; impostor trials score a
different speaker's clip in the **same** condition against that centroid. Both
analyses compute the same quantity; they differ only in how test clips are
selected. Verified: no test clip is an enrollment clip, and no speaker is tested
against material used to enrol them.

**The impostor population is fixed** across conditions. In a first design,
speakers lacking a condition silently dropped out of it, so the impostor pool
differed per condition and any cross-condition comparison would have measured
impostor availability. Only speakers holding every condition are used; the
impostor speaker set is verified identical in all six conditions.

**Duration is treated as a first-class variable.** Neutral clips average
1.4–1.9 s and shouted clips 2.5–3.6 s; for the *same phrase*, shouting runs
+0.80 s longer. Published figures put EER at 0.61% on full-length audio, 0.98% at
3 s and 1.48% at 2 s (ERes2NetV2, arXiv 2406.02167) — the contrast straddles that
range. We therefore report two analyses: **A**, duration-matched to 1.8–3.2 s,
and **B**, phrase-matched with the duration difference carried as a covariate.
Neither is reported alone. We state the trade-off rather than claiming it solved:
matching duration samples neutral's upper tail. Verified: all analysis-A clips
lie inside the band, and genuine and impostor median durations differ by ≤0.04 s
within every condition, so duration cannot drive the genuine/impostor separation.

**The trial manifest was frozen before any encoder was loaded**, and every
encoder scored identical trials. All fourteen have zero missing scores on the
identical 4,604 analysis-A rows, so no encoder was evaluated on a different
subset.

### 3.1 Statistical procedure

**The comparisons are paired.** Every encoder scored the same trials, so the
appropriate statistic is a bootstrap interval on the *difference* in EER, not
inspection of overlapping marginal intervals. The marginal-overlap test is
conservative; an earlier pass of this work used it and understated several real
differences.

**The resampling unit is the speaker, on both sides.** The trial list is a
directed graph on eight speakers: genuine trials are self-loops, impostor trials
are the 56 ordered edges. Each speaker therefore appears as an impostor under the
seven others, and resampling *enrollment* identities alone leaves a dropped
speaker in the pool as an impostor. We use the vertex bootstrap (Snijders and
Borgatti, 1999): draw the eight speakers with replacement and take the induced
sub-multigraph, so a speaker drawn *m* times contributes genuine trials with
weight *m* and impostor edge (*e*,*t*) with weight *m<sub>e</sub>m<sub>t</sub>*,
and a speaker not drawn contributes nothing on either side. B = 20,000 draws,
percentile intervals.

This correction matters more than it looks. It widens the **marginal** intervals
by a median factor of 1.11 and up to 1.58 for the lowest-error encoder, whose EER
rests on a handful of errors. It leaves the **paired differences** almost
unchanged (median width ratio 0.98) — because both encoders in a pair score the
same shared impostor clips, so the dependence largely cancels in the difference,
which is a second argument for the paired design. It nevertheless overturned two
conclusions of the previous draft (§5.1a).

**Multiple comparisons.** Families were declared before testing. The
**confirmatory** family is all **91** pairwise encoder comparisons — the test of
the pre-registered H1 — not the subset we chose to report, because correcting
only a reported subset understates the multiplicity. Two **exploratory** families
follow: corpus at matched size and regime (6 comparisons) and pretrain-only
versus fine-tuned (5). Holm-Bonferroni step-down within each family at
family-wise α = 0.05. The 14 marginal intervals are descriptive and carry no
claim. The bootstrap p-value floor at B = 20,000 is 1×10⁻⁴, below Holm's most
stringent threshold here (5.5×10⁻⁴), so no comparison is resolution-limited.

**Post-hoc selection is treated as post-hoc.** The lowest-error encoder was
identified after seeing marginal estimates. We therefore re-run the argmin
selection inside every bootstrap draw to obtain the selection procedure's own
sampling distribution, and report leave-one-speaker-out refits.

**Metrics** are EER and d′. Cosine similarity is not comparable across encoders
and is used only as supporting evidence. Per-speaker results are always reported;
no speaker is averaged away.

---

## 4. Encoders

Fourteen checkpoints spanning 3.15–20.8 M parameters, three architecture
families, two pre-training corpora, and both pretrain-only (`ptn`) and fine-tuned
(`ft_lm` large-margin, `ft_mix` cutmix/mixup) regimes. All consume raw 16 kHz
mono waveform through **one loader** and emit 192 dimensions, so no preprocessing
asymmetry exists between them. Training corpus is declared per checkpoint in the
released code rather than inferred from a model name at analysis time, so the
split cannot be redrawn to fit a result.

| id | params (measured) | pre-training corpus | regime | published Vox1-O † |
|---|---|---|---|---|
| ECAPA-TDNN | 20.80 M | VoxCeleb2 | — | 0.80% |
| CAMPPlus | 6.85 M | not declared by the vendor | — | none published |
| ReDimNet-b2 | 5.07 M | VoxCeleb2 | ptn | **none published for ptn** |
| ReDimNet-b3 | 3.23 M | VoxCeleb2 | ft_lm | 0.50% |
| ReDimNet-b3-ptn | 3.23 M | VoxCeleb2 | ptn | none published for ptn |
| ReDimNet-b5 | 7.66 M | VoxCeleb2 | ft_lm | 0.43% |
| ReDimNet-b5-ptn | 7.66 M | VoxCeleb2 | ptn | none published for ptn |
| ReDimNet-b6 | 15.02 M | VoxCeleb2 | ptn | **none published for ptn** |
| ReDimNet-b6-lm | 15.02 M | VoxCeleb2 | ft_lm | 0.40% |
| ReDimNet2-b6 | 12.39 M | VoxCeleb2 | ft_lm | **0.287%** |
| ReDimNet-S-ptn | 3.15 M | VoxBlink2 | ptn | 1.542% |
| ReDimNet-S | 3.15 M | VoxBlink2 + VoxCeleb2 + CN-Celeb | ft_mix | 0.936% |
| **ReDimNet-M-ptn** | **4.81 M** | **VoxBlink2** | ptn | 1.319% |
| ReDimNet-M | 4.81 M | VoxBlink2 + VoxCeleb2 + CN-Celeb | ft_mix | 0.835% |

† Third-party figures, **not measured here**, each verified against its source
and recorded in `VOX1_VERIFICATION.md`: the ReDimNet paper (arXiv 2407.18223,
Table 4), the IDRnD/redimnet `EVALUATION.md` per-checkpoint tables, the
SpeechBrain model card (VoxCeleb1-test cleaned), and the ReDimNet2 paper
(arXiv 2603.11841).

⚠️ **The published figures are regime-specific, and the b-series ones exist only
for the large-margin fine-tuned checkpoints.** There is **no published
pretrain-only Vox1-O figure for b2, b3, b5 or b6**. An earlier draft of this
table quoted the fine-tuned figures against the pretrain-only checkpoints we
actually ran, for b2 and b6. That was an attribution error and the cells are now
empty rather than filled with a number belonging to a different model.

Parameter counts are **measured from the loaded checkpoint**, not quoted. They
differ from published counts by about 8% for b2 and b3 and by **17% for b5**
(7.66 M measured against 9.2 M published), most likely a classifier-head
convention. We report what we ran.

CAMPPlus is included because a widely used open-source TTS system conditions on
it: it is the only member of the panel whose behaviour transfers directly to a
deployed generative system. It was extracted from that system's own checkpoint
(937 keys under `speaker_encoder.*`), loaded with a hard failure on any missing
key.

VoxCeleb2 holds roughly 6 k speakers; VoxBlink2 roughly 110 k.

---

## 5. Results

### 5.1 Encoder choice changes the answer

EER pooled over the five expressive conditions, analysis A, corrected bootstrap:

| encoder | params | corpus | EER | 95% CI |
|---|---|---|---|---|
| **ReDimNet-M / ptn** | 4.81 M | VoxBlink2 | **0.047** | [0.017, 0.090] |
| ReDimNet-M / ft_mix | 4.81 M | VoxBlink2+ | 0.058 | [0.023, 0.101] |
| ReDimNet-b6-lm | 15.02 M | VoxCeleb2 | 0.064 | [0.032, 0.089] |
| ReDimNet-b6 | 15.02 M | VoxCeleb2 | 0.067 | [0.028, 0.110] |
| ReDimNet-S / ptn | 3.15 M | VoxBlink2 | 0.072 | [0.031, 0.114] |
| ReDimNet-S / ft_mix | 3.15 M | VoxBlink2+ | 0.079 | [0.038, 0.119] |
| ReDimNet-b5 | 7.66 M | VoxCeleb2 | 0.086 | [0.046, 0.115] |
| ReDimNet2-b6 | 12.39 M | VoxCeleb2 | 0.089 | [0.044, 0.124] |
| ReDimNet-b3 | 3.23 M | VoxCeleb2 | 0.097 | [0.048, 0.133] |
| ReDimNet-b5-ptn | 7.66 M | VoxCeleb2 | 0.097 | [0.049, 0.139] |
| ReDimNet-b3-ptn | 3.23 M | VoxCeleb2 | 0.109 | [0.053, 0.153] |
| ReDimNet-b2 | 5.07 M | VoxCeleb2 | 0.133 | [0.069, 0.181] |
| ECAPA-TDNN | 20.80 M | VoxCeleb2 | 0.146 | [0.090, 0.178] |
| **CAMPPlus** | 6.85 M | — | **0.233** | [0.178, 0.280] |

Per condition (point estimates, all fourteen, identical trials):

| encoder | Neutral | Happy | Angry | Scared | Whisper | Shouting |
|---|---|---|---|---|---|---|
| ReDimNet-M/ptn | 0.000 | **0.031** | **0.027** | **0.050** | 0.038 | **0.062** |
| ReDimNet-M | 0.000 | 0.043 | 0.038 | 0.066 | **0.031** | 0.075 |
| ReDimNet-b6-lm | 0.000 | 0.035 | 0.047 | 0.075 | 0.069 | 0.069 |
| ReDimNet-b6 | 0.000 | 0.069 | 0.044 | 0.078 | 0.047 | 0.074 |
| ReDimNet-S/ptn | 0.000 | 0.047 | 0.047 | 0.074 | 0.060 | 0.094 |
| ReDimNet-S | 0.000 | 0.060 | 0.060 | 0.075 | 0.065 | 0.106 |
| ReDimNet-b5 | 0.000 | 0.078 | 0.075 | 0.091 | 0.069 | 0.112 |
| ReDimNet2-b6 | 0.000 | 0.056 | 0.072 | 0.096 | 0.078 | 0.112 |
| ReDimNet-b3 | 0.000 | 0.094 | 0.050 | 0.100 | 0.107 | 0.100 |
| ReDimNet-b5-ptn | 0.000 | 0.087 | 0.085 | 0.098 | 0.069 | 0.121 |
| ReDimNet-b3-ptn | 0.000 | 0.103 | 0.069 | 0.103 | 0.090 | 0.122 |
| ReDimNet-b2 | 0.000 | 0.112 | 0.085 | 0.112 | 0.091 | 0.156 |
| ECAPA-TDNN | 0.003 | 0.112 | 0.107 | 0.103 | 0.112 | 0.165 |
| CAMPPlus | 0.031 | 0.129 | 0.163 | 0.228 | 0.228 | 0.256 |

**A 7.4-fold spread on whispered speech** (0.031 to 0.228) between encoders that
see identical audio.

**H1 holds. 29 of the 91 pairwise comparisons survive Holm correction at
family-wise 0.05** (59 would be called established without correction). The
pre-registered falsification clause — all encoders equivalent with overlapping
intervals — did not fire.

### 5.1a The lowest-error encoder, and what that does and does not establish

`ReDimNet-M/ptn` (4.81 M) has the lowest observed error, 0.047. It was selected
*because* it was lowest and then compared with everything else, which is a
winner's-curse setup, so it is assessed as such.

**The selection is stable.** Re-running the argmin inside every bootstrap draw,
it is selected in **89.4%** of draws (next: b6-lm 5.6%, b6 3.3%). Dropping each
speaker in turn from both sides of the design, it is the lowest-error encoder in
**all eight** refits (0.035–0.056). Its error is lower than or equal to
ReDimNet-b6-lm's for **all eight** speakers individually.

**Its margin is not.** After family-wise correction it is separated from **six of
the thirteen** other encoders:

| separated after correction | not separated |
|---|---|
| ReDimNet-S, ReDimNet-b3, ReDimNet-b3-ptn, ReDimNet-b2, ECAPA-TDNN, CAMPPlus | ReDimNet-M/ft_mix, ReDimNet-b6-lm, ReDimNet-b6, ReDimNet-S/ptn, ReDimNet-b5, ReDimNet2-b6, ReDimNet-b5-ptn |

> ⛔ **Withdrawn from the previous draft.** That draft stated the 4.81 M model
> had established lower error than the two 15.02 M models
> (+0.017 [+0.001, +0.029] and +0.020 [+0.004, +0.033]). Under the correct
> resampling unit — resampling speakers rather than enrollment identities — both
> intervals include zero: **[−0.005, +0.033]** and **[−0.003, +0.037]**. Neither
> survives, uncorrected or corrected. The claim is withdrawn.
>
> The defensible statement is: *a 4.81 M model is among the lowest-error
> encoders in the panel, and is not distinguishable from models three times its
> size.* That is still a useful negative about parameter count; it is not a win.

### 5.1b Parameter count does not order the panel, and the published ranking does not transfer

**Spearman ρ(parameters, expressive EER) = +0.135** over the fourteen encoders —
no ordering, and if anything the wrong sign. The 20.8 M model ranks thirteenth of
fourteen. The 12.39 M model holding the panel's best published VoxCeleb1-O figure
(0.287%) ranks eighth here. The 4.81 M model holding one of the panel's *worst*
published figures (1.319%) ranks first.

Both of those comparisons are **regime-matched to their own published number** —
ReDimNet2-b6 is the fine-tuned checkpoint its 0.287% refers to, and
ReDimNet-M/ptn is the pretrain-only checkpoint its 1.319% refers to (see
`VOX1_VERIFICATION.md`). This matters because the b-series published figures
exist only for fine-tuned checkpoints, so a careless version of this comparison
would pair a published number with a model that did not produce it.

These are observed ranks and a descriptive correlation. **No interval is claimed
on them and none should be.** The correlation uses measured parameter counts; it
does not turn on any single model.

**Only 9 of the 14 checkpoints have a published Vox1-O figure at all.** CAMPPlus's
vendor publishes none; the pretrain-only b-series checkpoints have none because
their authors report fine-tuned results only. So "the published ranking does not
transfer" is a statement about the subset that *has* a published ranking, and it
is made as a pairing of specific correctly-attributed models rather than as a
correlation over the panel. A rank correlation against published figures is not
computed here, because it would be computed over a non-random 9 of 14.

**Corpus at matched size and regime.** Adding pretrain-only VoxCeleb2 checkpoints
makes it possible to hold *both* parameter count and training regime
approximately constant. Exploratory family E1, Holm-corrected within the family:

| pair | ΔEER | 95% CI | Bonferroni-level CI | status |
|---|---|---|---|---|
| **3.15 M vb2/ptn vs 3.23 M vox2/ptn** | **−0.037** | [−0.067, −0.013] | [−0.085, −0.003] | **survives** |
| **4.81 M vb2/ptn vs 5.07 M vox2/ptn** | **−0.086** | [−0.119, −0.040] | [−0.135, −0.030] | **survives** |
| 4.81 M vb2+ vs 5.07 M vox2/ptn | −0.075 | [−0.110, −0.035] | [−0.125, −0.025] | **survives** |
| 3.15 M vb2/ptn vs 3.23 M vox2/ft | −0.024 | [−0.060, −0.001] | [−0.078, +0.007] | does not survive |
| cross-size 3.15 M vb2/ptn vs 7.66 M vox2/ptn | −0.025 | [−0.043, −0.004] | [−0.052, +0.007] | does not survive |
| 3.15 M vb2+ vs 3.23 M vox2/ft | −0.018 | [−0.053, +0.007] | [−0.070, +0.016] | does not survive |

**Three of six survive correction**, including both regime-matched comparisons.
Both stay negative when any single speaker is dropped from both sides of the
design (−0.029 to −0.044; −0.069 to −0.099).

> ⛔ **Downgraded from the previous draft**, which said "five of six establish"
> and put in the abstract that a 3.15 M VoxBlink2 model outperforms a VoxCeleb2
> model **2.4 times its size**. That cross-size comparison does not survive
> correction within its family (Bonferroni-level CI [−0.052, +0.007]). It is
> suggestive only and is out of the abstract.

**This is an association, and it is confounded.** We trained nothing. **Every
VoxBlink2 checkpoint in the panel is M or S; every VoxCeleb2 checkpoint is
b-series or ReDimNet2. No released checkpoint crosses the two families.** So
"the larger-speaker-count pre-training corpus helps under expressive phonation"
and "the M/S architecture family is better under expressive phonation" are
**equally consistent with every number in this table**, and nothing here
separates them. Resolving it requires training, not checkpoint selection.

A further caution: the groups **overlap**. The 15.02 M VoxCeleb2 models have
lower error than both 3.15 M VoxBlink2 models. There is no clean corpus split in
this panel, and an earlier draft's claim of a universal corpus advantage is
withdrawn. What the data supports is the conditional statement only: *at
comparable parameter count and training regime, the larger-speaker-count corpus
is associated with lower error under expressive phonation.*

### 5.1c Fine-tuning: a general claim tested and withdrawn

An earlier version observed that for both VoxBlink2 architectures the
pretrain-only checkpoint had lower error, and proposed that large-margin or
mixup fine-tuning costs performance under expressive phonation. That rested on
two same-corpus pairs. We added pretrain-only checkpoints for three VoxCeleb2
architectures and tested five pairs. Exploratory family E2:

| corpus | arch | Δ (negative = pretrain-only lower) | 95% CI | status |
|---|---|---|---|---|
| VoxBlink2 | M | −0.011 | [−0.021, −0.001] | does not survive |
| VoxBlink2 | S | −0.006 | [−0.019, +0.004] | does not survive |
| VoxCeleb2 | b3 | **+0.012** | [−0.007, +0.031] | does not survive |
| VoxCeleb2 | b5 | **+0.012** | [−0.016, +0.031] | does not survive |
| VoxCeleb2 | b6 | **+0.003** | [−0.016, +0.024] | does not survive |

Pretrain-only is lower in 2 of 2 VoxBlink2 pairs and **0 of 3** VoxCeleb2 pairs,
and **none of the five survives correction**. The interpretation rule — that a
direction reversal across corpora would defeat a general claim — was written into
the analysis script before the three VoxCeleb2 pairs were computed.

**No general claim about fine-tuning and expressive robustness is supported, and
the earlier one is withdrawn.** What remains is a hypothesis for future work, not
a result: fine-tuning regime may interact with pre-training corpus. Testing it
requires training.

### 5.1d Stability across conditions and speakers

An M-series VoxBlink2 checkpoint has the lowest observed error in **all five**
expressive conditions (ptn in four; ft_mix on whisper).

Per speaker, pooled over expressive conditions:

| speaker | ReDimNet-M/ptn | ReDimNet-b6-lm | ECAPA-TDNN | CAMPPlus |
|---|---|---|---|---|
| Chrisa | 0.004 | 0.019 | 0.035 | 0.075 |
| Elena | 0.096 | 0.106 | 0.190 | 0.250 |
| Fotis | 0.035 | 0.046 | 0.140 | 0.185 |
| Gianna | 0.006 | 0.006 | 0.085 | 0.290 |
| Giouli | 0.004 | 0.006 | 0.046 | 0.096 |
| Irini | 0.040 | 0.065 | 0.110 | 0.300 |
| Pan | 0.035 | 0.071 | 0.154 | 0.325 |
| Synovia | 0.050 | 0.065 | 0.185 | 0.235 |

**Between-speaker variation is large** — the leading encoder ranges from 0.004
to 0.096, a 24-fold spread across eight people — which is itself the reason to
report speakers separately rather than pooled, and the reason eight speakers
cannot characterise the population.

d′ under shouting, five-encoder subset: 1.40, 1.88, 2.25, 3.24, 3.18.

Analyses A and B agree in ordering and direction at every condition, so the
result is not an artifact of duration matching.

### 5.1e The encoder inside a deployed TTS system

**CAMPPlus has the highest error of the fourteen.** All thirteen of its
comparisons survive family-wise correction, from +0.087 [+0.064, +0.127] against
ECAPA-TDNN to +0.185 [+0.150, +0.215] against the leader. It is the
highest-error encoder for **every one of the eight speakers** and **every one of
the six conditions**, including neutral (0.031 where every ReDimNet checkpoint is
0.000).

The mechanism is visible in the score distributions: its genuine scores are
ordinary, but its **impostor scores are far too high** (0.28–0.34 where ECAPA is
0.038 and ReDimNet-b6 is 0.034). It has a compressed embedding space — different
people land close together.

This is the most robust finding in the report. It survives the corrected
resampling, family-wise correction, and both per-speaker and per-condition
disaggregation.

**What this does not establish.** We measured the encoder, in isolation, on this
corpus. That a widely used TTS system conditions on it is a verified fact about
that system's code, not a measurement of its output. Whether a blurry
conditioning vector actually costs that system speaker fidelity — a decoder
failure versus faithful reproduction of a blurry target — is a separate
experiment that has not been run. **This report makes no claim about
text-to-speech output quality.**

### 5.2 "Shouting destroys identity" is partly a statement about the instrument

Shouting is the worst condition for ECAPA-TDNN, CAMPPlus and ReDimNet-b2. For
ReDimNet-b6 and b6-lm it is level with whisper and fear. The severity of the
phonation effect depends on which encoder is used to observe it. No interval is
computed on this interaction; it is reported as descriptive.

### 5.3 The synthetic null control overturns a cross-language finding

Measuring the same speaker across nine languages, ECAPA-TDNN reports a similarity
drop that we initially read as evidence of weak identity retention. The synthetic
voice — no larynx, no fatigue, no session state, true variation exactly zero —
**drifts by the same amount** in four of five encoders (human 0.070–0.089,
synthetic 0.043–0.090). The drift is encoder content sensitivity, not physiology.

The synthetic voice is nevertheless **more self-consistent than the human within
a language in all five encoders** (0.702 versus 0.537 for CAMPPlus), consistent
with the absence of physiological variation.

In the duration-matched Greek analysis, identity survives a language change
easily: the same speaker in English scores 0.458 against their Greek enrollment
where an impostor scores 0.034.

**Strength:** one human and one synthetic voice. Directionally consistent across
encoders; **suggestive, not established.** The Greek analysis covers two
speakers and is descriptive only.

### 5.4 Spectral denoising does not change the measurement

Denoised versus original audio on 10,765 twinned identical trials moves EER by at
most 0.039, and **whisper is among the least affected**. The pre-registered
expectation — that denoising would remove the aspiration noise defining a whisper
— is **not supported**. This is a clean pre-registered negative.

---

## 6. Confounds that invalidated our own analyses

Reported because each was written down as a result before it was caught, and each
is now a deterministic check in the released tool.

1. **Judging vocal effort by level.** Shouting was first reported as "does not
   transfer" on an RMS criterion. Loudness does not define shouting, and the
   analyzer peak-normalised first, so the statistic was crest factor.
   Level-independent measures (alpha ratio, H1–H2, voiced-run length) reverse the
   conclusion.
2. **Mixed comparison types.** A human baseline computed pairwise was set against
   a model score computed against a centroid. A centroid has its noise averaged
   out, producing a score above a pairwise ceiling — arithmetically impossible,
   and undetectable without checking.
3. **Impostor population drift.** Speakers lacking a condition dropped out of it,
   so the impostor pool varied per condition. See §3.
4. **The wrong test for paired data.** Two conclusions were drawn from
   overlapping marginal intervals. That test is conservative and wrong when every
   encoder scored identical trials; it understated real differences in both
   directions.
5. **The wrong resampling unit.** Resampling enrollment identities left a dropped
   speaker in the pool as an impostor. Correcting it withdrew two claims (§5.1a).
6. **No multiplicity control.** Roughly 49 intervals were reported at α = 0.05
   with no correction. Declaring families and applying Holm reduced 59 apparent
   establishments to 28.

### Claims withdrawn during this work

1. "Shouting does not transfer."
2. "Emotion costs no extra identity."
3. "A language change costs almost as much as changing the person."
4. "Encoders differ decisively" as stated from marginal-interval overlap.
5. "VoxBlink2 universally beats VoxCeleb2" — the groups overlap.
6. "Fine-tuning costs expressive robustness" — direction reverses by corpus.
7. "The 4.81 M model has lower error than all thirteen others."
8. "The 4.81 M model beats the two 15.02 M models."

---

## 7. Limitations

**Eight speakers.** No claim about encoders in general, no demographic
generalisation, no subgroup analysis. The 24-fold per-speaker spread shows
individual variation dominates, and eight draws cannot characterise it.

**Private corpus.** The encoder side is fully reproducible — all fourteen
checkpoints are public and twelve are MIT — but **no external researcher can
reproduce any number in this report.** Releasing code does not fix this.

**Architecture is fully confounded with pre-training corpus.** No released
checkpoint crosses the families. This is the single largest weakness in the
report and it cannot be resolved without training.

**Same-session enrollment and test.** Channel, microphone, room and vocal state
are shared, which makes the task easier than any deployment scenario — visible in
the near-zero neutral EERs — and could interact with condition, since a system
keying on channel would look artificially good at neutral. Absolute error rates
here are optimistic and **must never be quoted as comparable to VoxCeleb
figures**.

**Impostors are same-corpus, same-session, seven speakers.** Real systems face
impostors from other channels and demographics.

**EER resolution.** At 320 genuine and 448 impostor trials per cell, the metric's
granularity is roughly one trial, about 0.3%. Differences of 0.003 are at the
edge of what it can express.

**Post-hoc selection.** The leader was chosen after seeing marginal estimates.
§5.1a reports the selection frequency and leave-one-out refits rather than
treating the choice as pre-specified.

**Exploratory analyses.** The corpus comparison and the fine-tuning comparison
were **not pre-registered** and are labelled exploratory throughout. Only the
trial design, duration policy, enrollment, metrics, per-speaker reporting and the
falsification clause were fixed in advance.

**Acted, not elicited.** The emotional and phonatory states are performed. Acted
shouting may differ acoustically from spontaneous shouting.

**Checkpoint selection.** We used what the public hub exposes; b0, b1, b4 and
other ReDimNet2 sizes were not run, and no pre-registered rule governed which
checkpoints entered the panel.

**No causal claim is made anywhere in this report.**

---

## 8. Release

Trial manifest, evaluation code, integrity audit, figures and the frozen
protocol, including the two analysis scripts whose disagreement produced the
withdrawals in §5.1a and §5.1b.

The design checks are released in `spkproof` as `check-design`:
duration/condition confounding, impostor-pool drift, enrollment leakage, and
genuine-to-impostor ratio drift — each of which caught a real error in the work
above. Its `compare-encoders` command refuses to name a winner when the intervals
do not support one.
