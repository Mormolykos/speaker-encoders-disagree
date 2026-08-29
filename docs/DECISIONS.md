# DECISIONS — read this first

**2026-08-27/28. One writer: the Claude thread working `greek_tts`.**

If you have lost the thread, this file is the thread. `README.md` describes the
folder; this describes what was decided and why.

---

## Where this started

Goal: an expressive Greek TTS model, trained on the A1 corpus.

Two model reports were commissioned (Gemini, then GPT). Both framed the problem
as **"teach a model Greek."** Both were wrong about the hard part, and neither
asked what data existed.

## What was measured on day one

**Nothing was trained.** Chatterbox Multilingual was run as a baseline, using
real A1 recordings as reference clips. 144 clips: 12 held-out Greek probe
sentences x 2 speakers x 3 conditions x 2 reference languages.

| finding | evidence | status |
|---|---|---|
| Chatterbox speaks usable Greek | native-speaker listening | qualitative, CER not yet run |
| whisper transfers from a reference | devoicing, `artic_rate` matches real in 4/4 arms | measured |
| shouting transfers from a reference | `alpha_ratio` +4.58/+5.32/+6.63 vs real +4.24/+5.16/+6.75; voiced-run length +0.234 s at 12/12 | measured |
| reference LANGUAGE is irrelevant to emotion | English refs match in 4/4 arms; best arm overall is English | measured |
| reference language DOES cost identity | 90%/86% span retained with Greek refs, 81%/70% with English | **preliminary, ECAPA** |
| emotion costs no extra identity | model tracks the human's own drift in 4/4 Greek arms | **preliminary, ECAPA** |
| a ~0.07-0.09 identity deficit exists at neutral | vs held-out ceiling | **preliminary, ECAPA** |

### Two errors were made and corrected in-session. Do not reintroduce them.

1. **Shouting was first reported as "does not transfer", on RMS.** Wrong twice:
   loudness does not define shouting, and the analyzer peak-normalised every
   clip first, so the figure was crest factor. Corrected in
   `analyze_effort.py`, which uses only level-independent measures. The owner
   caught this by ear before the measurement did.
2. **Identity was first measured pairwise for humans and against a centroid for
   the model.** A centroid has its noise averaged out, so the model scored
   0.640 against a pairwise ceiling of 0.499 - impossible. Every quantity is
   now scored against the same held-out centroid.

---

## THE DECISION — 2026-08-28

**Do not train. Do not modify Chatterbox. Do not chase the ECAPA numbers above.**

The reason is not caution. It is that **the ruler is unvalidated**, and a check
during the session showed it is probably the wrong ruler:

> **Chatterbox does not use ECAPA. It uses CAMPPlus**
> (`chatterbox/models/s3gen/xvector.py`).

Every identity figure above was taken with a 2020 encoder that the model under
test does not use. Before spending GPU hours closing a 0.09 gap, establish that
the gap exists under an instrument worth trusting.

There is also a finding that stands on its own, with no model involved:

> **Pan's real whisper scores 0.19 against his own real neutral centroid.
> A different human scores 0.03.**

ECAPA nearly cannot distinguish him whispering from a stranger. That is
`spkproof`'s thesis, demonstrated on the owner's own voice.

### Next experiment: an encoder benchmark for spkproof

**Question:** which speaker representation is a trustworthy measurement
instrument for speaker identity under expressive speech?

Not "which encoder has the highest cosine." Cosines are not comparable across
encoders.

Candidates to verify from papers and implementations, not from forum opinion:
ECAPA-TDNN, CAMPPlus, WavLM-based, ReDimNet, ERes2Net.

Design constraints, agreed:

1. Identical clips through every encoder; each encoder's own prescribed
   preprocessing where it requires one.
2. Within-speaker similarity across conditions.
3. Between-speaker similarity as the negative control.
4. **Per-speaker results. Never average away a speaker who performs a condition
   weakly** - the owner names I03 and I08 on breathiness and low pitch.
   (Both are in A2, not A1.)
5. Human baseline: how far each real speaker's embedding moves from neutral.
6. Confidence intervals and effect sizes.
7. **EER and d-prime, not mean cosine** - the only threshold-free way to compare
   encoders on different similarity scales.
8. **Duration controlled.** The owner's two ECAPA enrollment sets differed by
   5 vs 8 minutes and that alone moved embeddings 0.15-0.38 cosine. Whisper
   clips here average 1.94 s; many fall under the ~2 s where encoders degrade.
   Duration must not masquerade as phonation.
9. **Trial pairs fixed in writing before running.** Five encoders x six
   conditions x several speakers is a large surface to find a flattering
   comparison on after the fact.

Only after that: recalibrate spkproof around the evidence, then re-run the
Chatterbox baseline with the validated encoder.

---

---

## 2026-08-28, later — WHISPER IS ALREADY PUBLISHED. SHOUTING IS NOT.

Verified before building anything, per the owner's instruction not to trust
forum claims.

**Golebiowska & Syga, "Enhancing Speaker Verification with Whispered Speech via
Post-Processing", arXiv 2604.20229 (2026).** Normal-vs-whispered EER: baseline
**6.77%**, theirs 5.27%. Whisper-vs-whisper **1.88%**, beating **ReDimNet-B2**
by 15%. And explicitly: *"we offer a summary of the most popular and
state-of-the-art speaker verification models in terms of their performance with
whispered speech."*

**That is the whisper encoder benchmark, already done.** Do not rebuild it.

What they did NOT do: **any phonation other than whisper.** No shouting, no
angry/scared/happy, nothing from the Dataset B trait space.

**So the design changes: shouting becomes the headline, whisper becomes the
CALIBRATION CONTROL.** If our whisper EER lands near their 6.77% baseline, the
pipeline is sound and the shouting numbers can be trusted. A known-answer
control plus an open question is a stronger design than the original.

Also from that abstract, and it settles the denoise question: *"the same
relative level of noise degrades speaker verification more on whispered speech
than on normal speech."* Noise processing is not neutral across phonation
types. The A/B against `<CORPUS_ORIGINAL>` is mandatory, not optional.

### Reference points to hit
- ReDimNet2: **0.287% EER** Vox1-O, 12.3M params (arXiv 2603.11841)
- ERes2NetV2: **0.61%** full / **0.98%** at 3 s / **1.48%** at 2 s (arXiv 2406.02167)

That last row is the duration control's justification: **EER more than doubles
between 3 s and 2 s.** A1 neutral averages 1.4-1.9 s, shouting 2.5-3.6 s. The
condition contrast straddles the cliff.

## Roster — measured 2026-08-28

**TARGETS (neutral + a condition, in quantity) - 8:**
Chrisa, Elena, Fotis, Gianna, Giouli, Pan, Synovia (A1) + **Irini** (A2:
Angry 1343, Happy 1345, Neutral 1100, Scared 502, Shouting 500, Whisper 1344).

**IMPOSTOR POOL - 17 identities.** Neutral-only speakers are fully usable here:
I01, I07, I02, I04, I06, I08, I03, I05, I09.

**Corrections to earlier readings of the tree - folders exist that hold no audio:**
- **I09 is NEUTRAL-ONLY.** 14,830 clips, 11 languages, 416 min. Its
  English and Greek folders are EMPTY. It is not a six-emotion speaker.
- **I05's six folders are nearly empty**: Shouting 10, Whisper 5, Angry 8,
  Happy 7, Scared 7, Neutral 452. Not usable as a target.
- I03 averages 1.03-1.10 s with ~90% of clips under 1.5 s.

### I09 vs Pan — measured, and it is not Pan

Language-matched over the nine languages they share, ECAPA:

| pair | cosine |
|---|---|
| Pan vs I09 | **0.030** |
| Pan vs Fotis (different men) | 0.109 |
| Pan vs Giouli (different, M/F) | 0.068 |
| Pan vs Pan, across language | 0.207 |

**Verdict: different identities.** The project memory guessed I09 was
Panos under a second name; ECAPA disagrees. **Still to be confirmed by the
owner, who recorded it** - his answer outranks this measurement.

⚠ **The third row is the finding.** Pan against Pan - one larynx - scores 0.207
across languages where he scores 0.429 in Greek. Same person, and a language
change costs nearly as much as changing the person (0.109). ECAPA's grip is
loose in exactly the regime we intend to measure. n=31 after the duration
filter and those clips are short, so language and duration are confounded here
too - this is a statement about the instrument being loose, not a number.

**Use it: "is I09 Pan?" becomes a validation case for the benchmark.** An
encoder that separates these pairs more confidently than ECAPA is demonstrably
the better instrument.

---

## 2026-08-28 — ⭐ EXPERIMENT A COMPLETE AND FROZEN

Protocol `PROTOCOL_A.md`, frozen before extraction. Manifest `trials.jsonl`,
11,935 trials, seed 20260828. 20,188/20,196 files embedded per encoder — the
SAME 8 failures in every encoder, so no encoder saw a different subset.
Results `RESULTS_A.md`, figures `figures/`, raw `scores.csv`.

### The headline

**EER under shouting, analysis A, speaker-stratified bootstrap 95% CI:**

| encoder | EER | 95% CI | d' |
|---|---|---|---|
| campplus | 0.257 | [0.169, 0.329] | 1.40 |
| ecapa | 0.165 | [0.087, 0.239] | 1.88 |
| redimnet_b2 | 0.156 | [0.073, 0.200] | 2.25 |
| **redimnet_b6** | **0.074** | [0.018, 0.100] | **3.24** |
| redimnet_b6_lm | 0.069 | [0.018, 0.107] | 3.18 |

**H1 HOLDS.** CAMPPlus and ReDimNet-b6 have non-overlapping CIs under shouting
AND whisper. Encoder choice is not a preference here; it changes the answer.

**H3 partially holds, and the nuance is the finding.** Shouting is the worst
condition for ecapa, campplus and b2. For b6/b6_lm it is level with whisper and
scared. **"Shouting destroys speaker identity" was partly a statement about the
instrument, not about shouting.**

**A and B AGREE** in ordering and direction at every condition. The result is
not an artifact of duration matching. The protocol's disagreement clause
(§15) did not fire.

**H4 FAILS — a clean negative.** Denoised vs original on identical trials moves
EER by at most 0.039, and **whisper is among the LEAST affected** (ecapa +0.013,
campplus −0.012, b6 0.000). The concern that spectral denoising had removed the
aspiration noise defining whisper is NOT supported. `<CORPUS>` is validated
for identity work; the H: drive is no longer needed in the loop.

**H5 REFUTED, and it was my own claim.** See retraction 3 below.

### ⚠️ THE FINDING THAT MATTERS DOWNSTREAM

**CAMPPlus is the worst encoder in the panel at every single condition —
including neutral (0.031 where ReDimNet is 0.000).**

Mechanism, from the Greek probe and fig2: its genuine scores are normal but its
**impostor scores are far too high** (0.28–0.34 where ecapa is 0.038 and b6
0.034). It has a compressed embedding space — it thinks different people sound
alike.

**Chatterbox uses CAMPPlus internally and CONDITIONS ON IT.** So the next
question is not "re-measure with a better ruler" but:

> **Is the identity slippage a decoder failure, or is the model faithfully
> reproducing a blurry target, because the speaker vector it was handed cannot
> separate people in the first place?**

That is `PROTOCOL_C.md`. It decides whether a LoRA could ever fix it.

---

## 2026-08-28 (late) — PANEL EXTENDED TO 12 ENCODERS. FROZEN.

`scores.csv`: 11,935 trials x 12 encoders, all from `emb_cache/`, same frozen
manifest. 20,188/20,196 files embedded per encoder — identical 8 failures
everywhere, so no encoder saw a different subset.

Panel spans **3.15–20.8 M parameters**, three architecture families, two
training corpora (VoxCeleb2 ~6k speakers; VoxBlink2 ~110k). Training corpus per
checkpoint is declared in `encoders.py: TRAINING_CORPUS` rather than inferred
from a model name at analysis time, so the split cannot be redrawn to fit a
result.

EER pooled over the five expressive conditions:

| encoder | params | corpus | EER |
|---|---|---|---|
| redimnet_M_vb2_ptn | 4.81 | VoxBlink2 | **0.042** |
| redimnet_M_vb2 | 4.81 | VoxBlink2+ | 0.051 |
| redimnet_b6_lm | 15.02 | VoxCeleb2 | 0.059 |
| redimnet_b6 | 15.02 | VoxCeleb2 | 0.062 |
| redimnet_S_vb2_ptn | 3.15 | VoxBlink2 | 0.064 |
| redimnet_S_vb2 | 3.15 | VoxBlink2+ | 0.073 |
| redimnet2_b6 | 12.39 | VoxCeleb2 | 0.083 |
| redimnet_b5 | 7.66 | VoxCeleb2 | 0.085 |
| redimnet_b3 | 3.23 | VoxCeleb2 | 0.090 |
| redimnet_b2 | 5.07 | VoxCeleb2 | 0.111 |
| ecapa | 20.80 | VoxCeleb2 | 0.120 |
| **campplus** | 6.85 | (in Chatterbox) | **0.201** |

### ⛔ RETRACTION 5 — "VoxBlink2 universally beats VoxCeleb2" is FALSE

Stated by me earlier today from a single comparison. **The groups OVERLAP:**
worst VoxBlink2 = 0.073, best VoxCeleb2 = 0.059. Two large VoxCeleb2 models
beat two small VoxBlink2 models. A clean corpus split does not exist in this
data and no output may claim one.

What may still survive, pending the paired analysis in `RESULTS_FINAL.md`:
- at **matched parameter count** VoxBlink2 leads (3.15M 0.064 vs 3.23M 0.090;
  4.81M 0.042 vs 5.07M 0.111)
- the lowest point estimate overall belongs to a **4.81 M** model, below the
  best VoxCeleb2 model at 15.02 M
- **pretrain-only beats fine-tuned** in both VoxBlink2 pairs (M 0.042 vs 0.051;
  S 0.064 vs 0.073)

⚠️ **A method error to not repeat.** Two of my earlier calls compared OVERLAPPING
MARGINAL confidence intervals and concluded "not separated". That test is
conservative and wrong here: every encoder scored IDENTICAL trials, so the
comparisons are PAIRED and the correct statistic is a bootstrap CI on the
DIFFERENCE. `analyze_final.py` does it properly. Marginal-interval overlap is
not evidence of no difference.

### THREE RETRACTIONS — all mine, all from this corpus

Recorded because a later thread inheriting only the surviving conclusions would
rebuild the dead ones.

1. **"Shouting does not transfer."** Withdrawn same day. Judged on RMS, which
   does not define shouting, and the analyzer peak-normalised first so the
   figure was crest factor. The owner caught it by ear before the measurement
   did. Corrected in `analyze_effort.py`.
2. **"Emotion costs no extra identity / the model beats the human baseline."**
   Withdrawn. HUMAN was scored pairwise and MODEL against a centroid; a centroid
   has its noise averaged out, so the model scored 0.640 against a pairwise
   ceiling of 0.499 — impossible. Same-comparison rule now enforced everywhere.
3. **"A language change costs almost as much as changing the person."**
   Withdrawn twice over. First the null control showed a synthetic voice drifts
   across languages as much as a human, so the drift is CONTENT sensitivity, not
   physiology. Then analysis G killed the magnitude claim outright: the same
   person in English scores 0.458 against their Greek enrollment where an
   impostor scores 0.034 (redimnet_b6, whisper). **Identity survives a language
   change easily.** The original claim came from Pan's 10-clip multilingual set
   with sub-1.5 s files — duration, not language.

### Limitations, recorded with the result and not below the fold

- Enrollment and test come from the **same recording session**. This is an
  easier task than VoxCeleb and the near-zero neutral EERs reflect that.
- The impostor pool is **7 speakers**.
- Neither invalidates the COMPARISON — every encoder faced identical trials —
  but neither supports an absolute claim such as "ReDimNet achieves 7% EER on
  expressive speech." **Only relative statements are licensed.**
- A modern encoder winning here does not make it universally better. The
  conclusion is scoped to this corpus and this question.

## Corpus decision

**Use `<CORPUS>\Dataset A1`.** Owner's call, and the measurements agree it is
the most processed copy.

Same 1,358 Giouli Greek whisper files across three copies:

| copy | total | mean clip |
|---|---|---|
| `<CORPUS_ORIGINAL>\Dataset A1` | 3,346 s | 2.46 s |
| `<CORPUS_DENOISED>\A1&A2&B\Dataset A1` | 2,867 s | 2.11 s |
| **`<CORPUS>\Dataset A1`** | **2,640 s** | **1.94 s** |

Chain appears to be original -> spectral denoise -> trim.

⚠ **Two hazards recorded, not yet resolved:**

- **Spectral denoising may remove the aspiration noise that DEFINES a whisper.**
  Day-one numbers came from the denoised copy. A subset from
  `<CORPUS_ORIGINAL>` must be run to test whether processing moves the result.
- **Trimming shortens clips**, and D: is the shortest copy. See constraint 8.

**A1 contains 7 speakers**, resolved 2026-08-28 by walking the tree: Chrisa,
Elena, Gianna, Giouli, Synovia (F), Fotis, Pan (M). The 17 identities in
`Speaker_Embeddings` span A1 + A2. The project memory recorded this split as
UNKNOWN; it is now known.

---

## 2026-08-28 (final) — ⭐ STATISTICAL INTEGRITY PASS. TWO MORE RETRACTIONS.

`integrity_pass.py` → `integrity_pass.log`, `INTEGRITY_RUN.md`, `INTEGRITY_PASS.md`.
No new data, no encoder run, no trial definition touched. B = 20,000.

`AUDIT.md` recorded three defects. All three are now fixed in analysis, and
**fixing them removed claims rather than adding them.**

### 1. The resampling unit was wrong — and it cost two claims

Each of the 8 speakers appears as an impostor under the 7 OTHERS
(`audit_integrity.log` item 7). Resampling ENROLL speakers dropped a speaker as
an enrollee and **left them in as an impostor**. The trial list is a directed
graph on 8 speakers — genuine trials are self-loops, impostor trials are the 56
ordered edges — so the correct resample is the **vertex bootstrap** (Snijders &
Borgatti 1999): draw the 8 speakers, take the induced sub-multigraph, edge
(e→t) weighted m_e·m_t. A speaker not drawn contributes to NEITHER side.

Both schemes were run on IDENTICAL draws, so the comparison is exact:

- **Marginal intervals were too narrow.** Width ratio median 1.11, max **1.58**
  — worst for the lowest-error encoders, whose EER rests on a handful of errors.
- **Paired differences were almost unaffected** (median 0.98). The reason is
  mechanical and belongs in the paper: both encoders in a pair score the SAME
  shared impostor clips, so the dependence **cancels in the difference**. This is
  a second, independent argument for the paired design.
- **Verdict: the old intervals were OPTIMISTIC, not invalid.**

### ⛔ RETRACTION 7 — "the 4.81 M model has lower error than all 13 others"

Post-hoc leader selection. It IS robust as an argmin: selected in **89.4%** of
resamples and the leader in **all 8** leave-one-speaker-out refits. But after
Holm correction it is separated from only **7 of 13** (**6 of 13** before the
tie-break fix of 2026-08-29). Correct wording: *lowest
observed error, among the lowest-error encoders, not distinguishable from seven
others.*

### ⛔ RETRACTION 8 — "it beats the two 15.02 M models"

`+0.017 [+0.001, +0.029]` and `+0.020 [+0.004, +0.033]` under the old scheme
become **[−0.005, +0.033]** and **[−0.003, +0.037]** under the correct one. Both
include zero. The old numbers reproduce exactly at B = 20,000, so **the flip is
the resampling unit alone, not the extra draws.**

### 2. Multiple comparisons — families declared, Holm applied

| family | n | survive | uncorrected |
|---|---|---|---|
| CONFIRMATORY — all pairwise (H1, `PROTOCOL_A` §3) | 91 | **28** | 59 |
| E1 exploratory — corpus at matched size/regime | 6 | **3** | 4 |
| E2 exploratory — pretrain-only vs fine-tuned | 5 | **0** | 1 |

The confirmatory family is all **91** pairs, not the 13 we chose to report —
correcting only a reported subset understates the multiplicity. p-floor at
B = 20,000 is 1e-4, below Holm's strictest threshold here (5.5e-4), so nothing
is resolution-limited.

### What SURVIVED, and it is the good news

- **H1 holds under correction.** 29/91 (was 28 before the tie-break fix).
- **CAMPPlus highest error of the 14: 13 of 13 survive.** Every speaker, every
  condition, no exception. The most robust finding in the project.
- **Both REGIME-MATCHED corpus comparisons survive Holm AND their
  Bonferroni-level intervals still exclude zero** (−0.037 [−0.085, −0.003];
  −0.086 [−0.135, −0.030]), and both stay negative dropping any single speaker.
- **Parameter count does not order the panel:** Spearman ρ = **+0.135**, n = 14.
- **Retraction 6 is reinforced:** 0 of 5 fine-tuning comparisons survive.

### Also downgraded

The "3.15 M beats a model 2.4× its size" line does **not** survive correction
(Bonf [−0.052, +0.007]). It was in the abstract. It is out.

### ⚠ Numbers that are NOT ours and must be verified before submission

Published Vox1-O figures quoted in `PAPER_DRAFT.md` §4 (0.29 / 0.40 / 0.57 /
0.835 / 1.319 %) are third-party model-card values carried over from earlier
notes. **Not measured here.** Each needs its source checked before publication.

### Verdict: STOP MEASURING. The paper is written.

`PAPER_DRAFT.md` is rewritten against the corrected numbers — 14-encoder tables,
a §3.1 statistical-procedure section, both withdrawals stated in place, and the
four binding limitations moved into the abstract. Further measurement cannot
help: the two constraints are 8 speakers and the architecture/corpus confound,
and neither is a measurement problem.

---

## 2026-08-29 — ⛔ EXPERIMENT B HEADLINE WITHDRAWN. RETRACTIONS 9 AND 10.

Full record: `ATTACK_B_VERDICT.md`. Logs `ATTACK_B*.md`, `GATE_F0.md`.
Withdrawn feature table preserved as `atlas_features_v1_WITHDRAWN.csv`.

The atlas was built, produced 40 findings, and was then attacked on the owner's
instruction. **The headline did not survive its own author's attack.**

### ⛔ RETRACTION 9 — "shouting flattens the spectrum by −11.7 dB"

Two findings, and they compound.

**K1 — pitch and effort have ZERO overlap in this corpus.** Neutral and shouted
F0 distributions do not touch for any of the 8 speakers (e.g. Chrisa neutral
7.0–11.8 st, shouting 18.8–24.0 st; overlap 0.0 for all eight). They are
**completely confounded by how the recording was made.** No matching, covariate
or resampling separates them. Structural, like the architecture/corpus confound
in Experiment A.

**K2 — the measure is invalid across F0.** `alpha_ratio` is a band mean in dB.
Raising F0 spaces the harmonics further apart, so a fixed band holds fewer peaks
and more valley and the mean falls **with no change to the voice.** Measured on
synthetic signals with the envelope held EXACTLY fixed, sweeping only F0 over
the corpus excursion:

| envelope | Δ alpha_ratio | share of the claim | Δ hammarberg | share |
|---|---|---|---|---|
| flat | −3.24 | 28% | +0.08 | 1% |
| −12 dB/oct | −5.85 | 50% | **−9.64** | **95%** |
| formant | **−7.92** | **68%** | −5.06 | 50% |

**I claimed an 11.7 dB effect with an instrument whose artifact budget is
12.09 dB.** That was never a measurement.

### ⛔ RETRACTION 10 — the TTS transfer numbers

One usable speaker (Pan's own baseline departs from the other seven in BOTH
languages), 12 sentences, one reference clip, no generation-variance control,
wrong engine (Chatterbox, not Fish), and it compared the descriptors K2 just
invalidated. No evidential weight. Withdrawn entirely.

### ⚠️ THREE METHOD ERRORS OF MINE, ALSO RETRACTED

1. **"× null band" effect sizes are meaningless.** The B0 null band is the
   standard error of a mean over ~680 phrases and shrinks as 1/√n. "52× null"
   describes sample size, not magnitude. Never use it again.
2. **"Product specification" / "missing mechanism" were unjustified.** What was
   measured is that two recording conditions differ on some numbers. Nothing
   shows that moving them changes what anyone hears, or that identity survives.
   **The chain synthetic → intervention → more human → identity preserved has
   zero evidence at every link.**
3. **The first channel probe was wrong** — it compared absolute levels, which
   gain-invariant descriptors cannot respond to.

### ✅ WHAT THE ATTACK COULD NOT KILL

- **Clipping ELIMINATED** — zero samples at full scale, any condition, n=150/cell.
- **Denoising/trimming ELIMINATED for the 4 speakers with un-denoised twins**
  (delta-of-deltas ≤5% vs a 25% criterion). For Chrisa, Elena, Giouli, Synovia
  the check **did not run** — that is not a pass.
- **Level normalisation found and harmless:** every shouted clip is normalised to
  exactly −3.31 dBFS, neutral sits at −9 to −21. Pure gain; all descriptors are
  gain-invariant with a test at import.
- **Channel drift NOT eliminated** — noise-floor tilt moves up to 4.5 dB,
  inconsistent in sign.
- **Surviving findings:** F0 +11.3 st under shouting (measured directly, immune
  to K2); **`h1_h2` +8.6 dB under FEAR, 8/8, which gets STRONGER under attack**
  because F0 alone pushes it the other way; `cpp` −7.3 dB under whisper.

### ⭐ THE PROCESS FIX — `gate_f0.py`, and it runs BEFORE analysis

A descriptor is now inadmissible until its **F0 artifact budget** is measured:
sweep F0 with the envelope held fixed, record how far it moves. The gate proved
its own sensitivity by rejecting the two measures already known to be broken,
**and it rejected my first two attempted replacements** (cepstral liftering
6.3–15.5 dB; direct fits to harmonic peaks 7.5–9.7 dB).

| measure | artifact budget dB |
|---|---|
| `alpha_ratio` (withdrawn) | 12.09 |
| `hammarberg` (withdrawn) | 17.33 |
| **`hb_1k2k_2k5k`** (new) | **1.16** |
| `hb_400_1k` (new) | 1.65 |

The survivors sample the envelope **only at harmonic peaks** — where the peak
amplitude IS the envelope whatever the spacing — and **only above the highest
fundamental in the corpus**, so nothing is extrapolated. Budgets are hardcoded in
`atlas.py: F0_ARTIFACT_BUDGET_DB` so no analysis can quote an effect without the
artifact it sits on.

**Standing rule from this failure: run the instrument-validity check FIRST. It
took five minutes and it would have prevented a day of work.** This is the same
error as retraction 1 (RMS after peak-normalising) — measuring before checking
what the measure responds to.

### Next, in order

1. Re-extract with the gated descriptors (running).
2. `gate_real.py` — empirical invariance on real neutral speech. If the new
   descriptor is not clearly less pitch-coupled than `alpha_ratio`
   (median |r| ≈ 0.2), the synthetic gate was optimistic and **B stops there.**
3. Only then re-run the atlas, reading every effect against a 1.16 dB budget.

**Even a clean measure cannot attribute anything to effort rather than pitch —
K1 is unfixable in this corpus.** Attribution needs a different corpus or the
intervention test (DSP change → listening panel → identity check), neither of
which exists.

---

## Status of day-one results

**PRELIMINARY BASELINE, ECAPA-BASED. Not a final claim.** Preserved in
`identity.csv`, `effort.csv`, `phonation.csv`, `out/`. Re-run against the
validated encoder before any of it is published or used as a training target.

`phonation.csv` is superseded by `effort.csv` for anything about shouting.

---

## 2026-08-29 — ⭐ EXPERIMENT D COMPLETE. THE OWNER'S OWN EXPERIMENT, AND IT ANSWERS.

`PROTOCOL_D.md` (frozen before anything was computed, two amendments both made
before any arm was scored) → `build_enroll_d.py` → `validate_d.py` →
`score_d.py` → `analyze_d.py`. Deliverables `RESULTS_D.md`, `VALIDATION_D.md`,
`ENROLL_D.md`. CPU only, no GPU, no new audio, no training, Experiment B not
touched. `trials.jsonl`, `enrollment.json` and `scores.csv` were opened
read-only and are unchanged.

**Question:** does enrolling a speaker on expressive material instead of
neutral-only recover the recognition loss under expressive speech?

**Answer: yes, on all 14 encoders — and the mechanism is the opposite of the
intuitive one.**

### The design, and why the trial list had to shrink

Every expressive clip of a target speaker in `emb_cache/` is already a TEST clip
in the frozen list. Enrolling on one without removing it from testing is
enrollment leakage. So D uses a declared SUBSET: 18 enrollment clips per arm per
speaker withdrawn from testing, 16 genuine test clips per expressive cell, all
2,688 analysis-A impostor trials unchanged. 3,616 trials, scored under 7 arms ×
14 encoders, all arms on IDENTICAL trials so every comparison is paired.

⚠️ **D's numbers are therefore NOT comparable with `RESULTS_A.md`,
`RESULTS_FINAL.md` or `PAPER_DRAFT.md`.** D enrols on ~38 s where A enrolled on
~85 s. The `neutral` arm inside D is D's own baseline and was re-measured, never
quoted.

### The duration trap was disarmed — and it turned out not to be the threat

Enrollment sets are matched on BOTH minutes (±0.5 s of a per-speaker target) and
clip count (18), in the frozen 1.8–3.2 s band. Matching minutes alone would have
traded a duration confound for a *count* confound, because a centroid is a mean
of N vectors.

Then the instrument was measured before it was used, and this is the finding
that reframes the recorded trap:

| calibration | value |
|---|---|
| EER movement per second of enrollment audio (13 s → 38 s) | **0.00015** |
| worst movement the ±0.5 s tolerance could cause | **0.00008** |
| EER movement when composition is HELD CONSTANT and only the clips are redrawn | **0.007–0.037** |

**The confound the experiment was built to avoid is ~100× smaller than the noise
it has to see through.** Equalising minutes was cheap and correct and it is not
what limits the answer. What limits it is that an 18-clip centroid is a noisy
object. Recorded so a later thread does not spend another day defending against
the wrong threat: **at these sizes, WHICH clips you draw matters enormously more
than HOW MANY SECONDS you draw.**

### Results

- **H1 ESTABLISHED, unanimously.** `mixed6` (3 clips of each of the six states)
  beats neutral-only on pooled expressive EER for **14 of 14** encoders, every
  one surviving Holm over the family of 14 **and** clearing its own null band.
  ΔEER −0.025 (`redimnet_M_vb2_ptn`) to −0.106 (`campplus`). Recovery of the
  expressive loss runs ~60–90% for most encoders, lowest on whisper (~20–45%).
- **⚠️ THE MECHANISM IS COVERAGE, NOT EXPRESSIVENESS.** The E1 transfer matrix:
  diagonal median **−0.0823**, off-diagonal median **+0.0099**, and only 9 of 20
  transfer cells improve at all. Enrolling on ONE expressive state helps that
  state and slightly HARMS the others — every non-whisper enrollment makes
  whispered speech worse. `mixed6` carries a third as much of each state and
  still improves all five conditions, because it holds matched material for each.
  **Deployment reading: do not guess which state a user will be in. Guessing
  wrong is worse than enrolling on calm speech. Spread enrollment across states.**
- **H2 FALSIFIED BY ITS OWN PRE-REGISTERED BAR — and the reason is POWER, not
  direction.** Matched-state enrollment needed 35 of 70 cells under Holm; it got
  10. But **all 70 point estimates improve**, several the largest effects in the
  experiment (`campplus` on Shouting, −0.244). The diagnostic that settles it:
  the same per-condition test applied to `mixed6` — which sails through F1 —
  survives Holm in only **2 of 70**. F1 pools 640 genuine trials, F2 tests 128 at
  a time against a family five times larger. **The bar was set without a power
  calculation. It stands as written and was not adjusted after the fact.**
  ⛔ **No output may claim that mixed enrollment beats matched-state enrollment.**
- **F3 — the price.** 10 of 14 encoders get WORSE on held-out neutral speech
  under mixed enrollment, none surviving Holm. `campplus` is the one to watch:
  +0.042, p = 0.0049 against a rank-1 Holm threshold of 0.0036 — misses by a
  hair. **Suggestive, not established**, but it is the direction a deployment
  feels, and it is the price of the F1 gain.
- **Giouli does not benefit** (3/14 encoders, median +0.004) where every other
  speaker improves on 13/14 or 14/14. Reported as seven of eight, not as eight.

### ⛔ AN INSTRUMENT DEFECT FOUND BY THE VALIDATION GATE, BEFORE ANY ARM WAS SCORED

**`integrity_pass.py: eer_w` does not break ties the way the reference
estimator does.** It takes `argmin|frr − far|`, which returns the FIRST
threshold at the minimum gap; `spkproof.panel.equal_error_rate` breaks that tie
by the SMALLEST EER. ⚠️ **CORRECTED 2026-08-29, same day — the first measurement of this defect was
taken in the wrong regime and understated it ~28x.** Validation V2 compared the
two rules at UNIT weights and reported 2.2e-4. **The bootstrap never runs at unit
weights.** It runs at integer speaker multiplicities, where FRR and FAR take
fewer distinct values, ties are far more common, and the rules diverge further.
Every interval in this project comes from those draws.

Measured where it lives (`tiebreak_check.py` -> `TIEBREAK.md`), over the actual
analysis draws, B = 20,000:

| | unit weights | under weighted draws |
|---|---|---|
| Experiment A, 11,935 trials | 0.0 | **0.0063** |
| Experiment D, 2,880 trials | 2.2e-4 | **0.0063** |

**The honest figure is 0.006** — the same order as D's null band (0.007-0.037)
and a quarter of D's smallest claimed effect (0.025). It affects 1.2-2.2% of
draws: a rare, large tail, not a rounding difference.

**Neither experiment's conclusions move, and that was measured, not assumed:**

- ⚠️ **CORRECTED 2026-08-29 (later), by the orchestrator thread: ONE DECISION DID
  CHANGE.** The claim in this entry — "28 of 91 under BOTH estimators, zero
  decisions change" — was written before `integrity_pass.py` itself was fixed.
  Applying the corrected tie-break to `eer_w` and re-running the full pass gives
  **29 of 91**, not 28. `redimnet_b5_ptn` vs the leader moved p = 0.0009 → 0.0006
  and crossed the Holm threshold, so the leader is now separated from **7 of 13**,
  not 6.

  The check that missed it was not wrong, it was aimed one step short: it compared
  estimators on the *existing* survivor counts rather than re-running the pass
  with the fix in place. A flip sitting 3e-4 from a threshold is invisible to any
  comparison that does not recompute the threshold.

  **Nothing else moved.** CAMPPlus 13/13, E1 3/6, E2 0/5, Spearman +0.135, leader
  argmin 89.4%, marginal width ratios all identical. The change is in the
  direction of MORE evidence, and the flipped comparison sits exactly on the
  correction boundary — it should be described that way, not as solidly
  established.
- **Experiment D: 14/14 under both.** D used `dcore.eer_exact` throughout, so
  its reported numbers are already the corrected ones; the counterfactual was run
  to confirm the choice did not manufacture the result.

**The lesson, and it is the same one as retractions 1 and 9 wearing a new hat:
checking an estimator at a convenient operating point is not checking the
estimator.** V2 now measures under weighted draws as well (V2c).

This is the third time the standing rule has paid: RMS after peak-normalising
(retraction 1), an 11.7 dB claim on a 12.09 dB instrument (retraction 9), and
now a tie-break that is invisible until the trial count drops. **Validate the
instrument before measuring with it.**

### Confounds named in advance and NOT resolved

- **C1 — level.** Every shouted clip is normalised to −3.31 dBFS, neutral to −9
  to −21 dBFS, so `only_Shouting` enrols and tests at matched level. Measuring
  level is an acoustic descriptor and out of scope by owner instruction, so C1
  was named in `PROTOCOL_D` §7.5 before the run and is bounded, not resolved, by
  the `mixed6` discriminator.
- **C2 — phrase overlap.** The corpus is parallel so enrollment/test phrase
  disjointness is unsatisfiable (measured: 150 distinct phrases for Chrisa
  against 224 slots). Pre-registered sensitivity analysis run instead:
  **0 of 14 directions flip** on the phrase-clean subset, arm-to-arm overlap
  spread 3.2 pp against a 5 pp trigger. C2 does not explain the result.
- **⚠️ SAME RECORDING BLOCK.** The winning arms enrol on clips recorded in the
  same session, same state, one take, as the test clips. Disjoint clips — V4
  proves zero leakage — but a deployed system enrols today and is tested next
  month. Not separable here: there is no second session. **The DIRECTION of F1 is
  solid; its MAGNITUDE is an upper bound and must be quoted as one.**

### What must NOT be done next

No dose sweep crossed with composition, no acoustic descriptor, no Experiment B
revival, no training, no new audio. Experiment D is closed. The two binding
limits are 8 speakers and one recording session, and neither is a measurement
problem.

### 2026-08-29 (later) — ✅ THE CONFOUND THAT MATTERED: expressiveness vs acoustic diversity

`PROTOCOL_D.md` amendment 3 → `control_d.py` → `CONTROL_D.md`. Post-hoc control,
labelled as one, with its reading rule fixed **before** it was computed.

**The gap.** `mixed6` differs from `neutral` in TWO ways, not one: it holds
expressive material AND it has more acoustic spread. F1 cannot separate them,
and D's own calibration is why that matters — clip selection alone moves EER
0.007–0.037 while the weakest F1 effect is 0.025. If spread were doing the work,
the instruction would be *"enrol on varied clips"* — a different product on the
same data.

**The control.** Two NEUTRAL-ONLY arms, 18 clips, matched on minutes and count
like every other arm, drawn from the frozen neutral pool so the trial subset is
untouched: `neutral_spread` (maximum embedding dispersion) and `neutral_tight`
(minimum). Dispersion = `1 − ‖c‖²`, the mean squared distance to the set's own
centroid. Selection runs **per encoder in that encoder's own space**, which hands
the diversity hypothesis its best available case.

**Pre-committed bar: recovery share ≥ 0.50 → the instruction is "varied clips".**

| quantity | value |
|---|---|
| gain to explain, median ΔEER(`mixed6` − `neutral`) | **−0.0648** |
| diversity control, median ΔEER(`neutral_spread` − `neutral`) | **+0.0019** |
| **recovery share** | **−0.029** (bar was 0.50) |
| dispersion lift achieved, `neutral` → `neutral_spread` | **+17%** |
| `mixed6` still better than max-spread neutral | **14/14** Holm + null band |

**VERDICT: COMPOSITION. Spread does not substitute for state coverage.**
Dispersion was moved in BOTH directions (0.21–0.49 across the panel) and EER did
not follow it either way.

⚠️ **The limit declared in advance FIRES, and it bounds the claim.** `mixed6` is
more dispersed than **any** neutral-only set can be — reachable on **0 of 14**
encoders. So dispersion and composition stay confounded *at the level mixed6
operates at*. What is established is narrower and must be written narrowly:
**within the range a neutral-only set can reach, dispersion does nothing.**

**Two independent findings close the remaining gap, and neither is a dispersion
story:**
1. On **5 of 14** encoders the max-spread neutral arm is *at least as dispersed*
   as a typical single-state expressive arm. It delivers ≈0; the single-state arm
   delivers its column of F2. **Matched on dispersion, composition still wins.**
2. **E1 refutes generic diversity directly.** A single-state arm is far more
   dispersed than `neutral` relative to the test material, yet it *harms* the
   conditions it does not match (off-diagonal median **+0.0099**). If dispersion
   per se were the mechanism that number would be negative.

⛔ **A BUG THE REPORT'S OWN TABLE CAUGHT.** The first run had the objective sign
inverted, so `neutral_spread` actually held the MINIMUM-dispersion set and
`neutral_tight` the maximum. It was visible immediately because the achieved
dispersion table showed "tight" above "spread". Fixed and re-run. **Both arms
land within ±0.006 of zero either way, so the conclusion never depended on it** —
but the lesson is that reporting the achieved value of a manipulation, not just
its label, is what makes a control auditable.
