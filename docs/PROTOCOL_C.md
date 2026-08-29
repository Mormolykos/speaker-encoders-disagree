# PROTOCOL — Experiment C: is Chatterbox's identity loss a decoder failure or a conditioning failure?

**Status: DRAFT, not yet frozen.** Freeze before scoring anything.
Depends on Experiment A being complete and frozen — it is (`RESULTS_A.md`).

---

## 1. Why this experiment exists, and why it is not "redo it with a better ruler"

Experiment A established two things that change the question:

- **ReDimNet-b6 is a materially better instrument** than ECAPA or CAMPPlus under
  expressive phonation (EER 0.074 vs 0.165 vs 0.257 under shouting,
  non-overlapping CIs against CAMPPlus).
- **CAMPPlus is the worst encoder in the panel at every condition**, and the
  mechanism is that its *impostor* scores are far too high (0.28-0.34 against
  0.034 for b6). It has a compressed space: different people look alike to it.

**Chatterbox conditions on CAMPPlus.** `models/s3gen/s3gen.py` calls
`self.speaker_encoder.inference(ref_wav_16)` and that vector is what tells the
model who to sound like.

So the owner's observation — *"when it's shouting, it doesn't sound like me"* —
has two incompatible explanations, and they imply opposite engineering actions:

| | mechanism | implication |
|---|---|---|
| **CONDITIONING failure** | the speaker vector handed to the model is blurry, and the model reproduces it faithfully | a LoRA on the decoder **cannot fix this**. Replace or augment the speaker encoder |
| **SYNTHESIS failure** | the target was clear and the model failed to hit it | a LoRA/fine-tune **is** the right tool |

**This experiment distinguishes them.** That is its whole purpose. It is worth
running before any training decision because it decides whether the training
decision is even coherent.

## 2. Hypotheses

- **C1** Generated clips score HIGH against the reference under CAMPPlus and
  LOW under ReDimNet-b6 → conditioning failure.
- **C2** Generated clips score LOW under both → synthesis failure.
- **C3** Generated clips score HIGH under both → no identity deficit is visible
  at the embedding level, and what the owner hears is carried by something these
  encoders do not represent. **This outcome must be reported, not explained
  away.** It would mean the whole embedding-based framing is insufficient and
  the next step is perceptual, not metric.

**Pre-registered expectation:** C1, weakly held. It is the only explanation that
accounts for A's CAMPPlus result and the owner's ear at once. Recorded as an
expectation, NOT a result.

## 3. Material — frozen, already generated

`out/` — **144 clips**, generated 2026-08-27 before any of this was known:
12 held-out Greek probe sentences x 2 speakers x 3 conditions
(neutral/whisper/shouting) x 2 reference languages (Greek, English).
Provenance in `out/manifest*.json`. **Nothing is regenerated.** Chatterbox is
not re-run, not modified, not fine-tuned.

References in `refs/` — 12 clips, script line 1356, from
`<CORPUS_DENOISED>`. Note this differs from the `D:` copy used
in Experiment A. **A's H4 result licenses ignoring that difference**: denoising
moved EER by at most 0.039 and whisper was among the least affected. Recorded
here so the inconsistency is visible rather than buried.

## 4. Encoders

`campplus` — **what the model actually saw.** Mandatory.
`redimnet_b6` — **the validated instrument.** Mandatory.
`ecapa` — carried only for continuity with the day-one preliminary numbers, so
the two can be compared directly. Not used for any conclusion.

Identical loader (`encoders.py`), identical audio, as in Experiment A.

## 5. The three quantities, all on one scale

For every generated clip, and separately for every encoder:

1. **to the reference clip** — the exact audio the model was conditioned on.
   This is "did the model hit the target it was given".
2. **to the speaker's held-out NEUTRAL enrollment centroid** — the same
   quantity Experiment A computed for real clips. This is "is it the right
   person".
3. **the human reference distribution** — real clips of that speaker in that
   condition, scored against the same centroid, from A's cached embeddings.

**The test is placement, not a bare number.** Does a generated clip fall inside
the distribution real recordings of that person occupy in that condition, or
below it? A bare cosine means nothing; a percentile against the human
distribution means something.

This is the same-comparison rule that the day-one measurement violated (it
scored humans pairwise and the model against a centroid, producing an impossible
0.640 against a 0.499 ceiling). **Every quantity here is clip -> centroid.**

## 6. Metrics

- Mean similarity per (encoder, speaker, condition, reference language), with
  bootstrap 95% CIs over clips.
- **Percentile placement** of each generated clip within the matched human
  distribution.
- **The discriminating statistic:** rank correlation and mean difference between
  CAMPPlus placement and ReDimNet-b6 placement on the SAME clips. C1 predicts a
  large positive gap (CAMPPlus flatters); C2 predicts both low; C3 both high.

n = 12 clips per cell. **This is small.** No EER is computed for generated
clips — there is no impostor structure and n does not support it. Conclusions
are restricted to direction and placement, with intervals shown.

## 7. Per-speaker and per-condition reporting

Both speakers reported separately, always. Both reference languages reported
separately — A found no evidence that language harms identity, so a difference
here would be about the TTS pipeline, not the encoder.

## 8. What would falsify the interesting result

- C3 (both high) → the embedding framing is insufficient; report it and move to
  perceptual evaluation rather than searching for a metric that agrees with the
  ear.
- If CAMPPlus and ReDimNet-b6 agree closely on placement, the conditioning
  hypothesis is dead regardless of the absolute level.
- If Greek-reference and English-reference clips differ sharply, that is a
  pipeline finding and must not be folded into the conditioning conclusion.

## 9. What this experiment does NOT do

No training. No modification of Chatterbox. No regeneration of audio. No claim
about which TTS system is better. No absolute claim about ReDimNet performance —
Experiment A's limitations (same-session enrollment, 7-speaker impostor pool)
carry forward and licence only relative statements.

## 10. Reproducibility

Seed 20260828. Embeddings reuse `emb_cache/` where paths match, extending it for
the 144 generated clips and 12 references. Environment as `CLEANUP.md`.

---

## AMENDMENTS

*(none — append with a date; never edit above this line)*
