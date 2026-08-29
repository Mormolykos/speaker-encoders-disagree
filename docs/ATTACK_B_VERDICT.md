# Attack on Experiment B — verdict

**2026-08-29. Five rounds, run against the frozen `atlas_features.csv`
(63,244 clips) and against synthetic control signals. Written to destroy the
result, not to defend it.**

Logs: `ATTACK_B.md`, `ATTACK_B2.md`, `ATTACK_B3.md`, `ATTACK_B4.md`,
`ATTACK_B5.md`. Code: `attack_b.py` … `attack_b5.py`.

---

## The headline is dead

**Claim under attack:** *"Shouting flattens the spectrum by −11.7 dB
(`alpha_ratio`) and −10.1 dB (`hammarberg`), consistently across 8 speakers, and
that is the specification a post-processor must reproduce."*

**Two findings kill it, and they compound.**

### K1 — F0 and vocal effort have ZERO overlap in this corpus

Neutral and shouted F0 distributions do not touch, for any speaker:

| speaker | neutral F0 (semitones) | shouting F0 | overlap |
|---|---|---|---|
| Chrisa | 7.0 – 11.8 | 18.8 – 24.0 | **0.0** |
| Elena | 9.0 – 14.0 | 20.8 – 24.4 | **0.0** |
| Fotis | 0.5 – 9.2 | 18.5 – 21.2 | **0.0** |
| Gianna | 10.4 – 14.1 | 20.1 – 24.9 | **0.0** |
| Giouli | 12.5 – 16.7 | 21.6 – 24.9 | **0.0** |
| Irini | 9.6 – 13.6 | 14.3 – 19.5 | **0.0** |
| Pan | 2.1 – 11.7 | 18.6 – 23.6 | **0.0** |
| Synovia | 11.0 – 15.3 | 18.5 – 27.3 | **0.0** |

Pitch and effort are **completely confounded by design of the recording**. No
matching, regression, covariate adjustment or resampling can separate them. This
is structural, like the architecture/corpus confound that limits Experiment A,
and it cannot be fixed by analysis.

### K2 — `alpha_ratio` and `hammarberg` are not valid across different F0

`alpha_ratio` is a band-mean difference in dB. Raising F0 spaces the harmonics
further apart, so a fixed band holds fewer harmonic peaks and more
inter-harmonic valley, and the band-mean falls **for arithmetic reasons with no
change in the voice at all**.

Measured on synthetic signals with the spectral envelope held **completely
fixed**, sweeping only F0 across the corpus excursion (150 → 275 Hz, +10.5 st):

| envelope | Δ `alpha_ratio` | share of the −11.7 dB claim | Δ `hammarberg` | share of the −10.1 dB claim |
|---|---|---|---|---|
| flat | −3.24 dB | 28% | +0.08 | 1% |
| −12 dB/oct source tilt | −5.85 dB | 50% | **−9.64 dB** | **95%** |
| formant envelope (most speech-like) | **−7.92 dB** | **68%** | −5.06 dB | 50% |

**With the most realistic envelope, 68% of the shouting `alpha_ratio` effect is
reproduced by pitch alone.** For `hammarberg` under a source tilt, essentially
all of it is.

**K1 + K2 together:** a large and unquantifiable share of the spectral findings
is a measurement artifact of comparing band-means across non-overlapping F0
ranges, and the corpus contains no data that can bound that share.

**Verdict: WITHDRAWN.** The shouting spectral result carries no independent
information beyond the pitch result, and must not be described as a
specification, a mechanism, or a gap.

---

## What the attack did NOT kill

Ruled out as explanations, with evidence:

| attack | result |
|---|---|
| **Clipping** — distortion adds HF energy and would lower `alpha_ratio` | **ELIMINATED.** Zero samples at full scale in any condition, any speaker (n=150 per cell). |
| **Denoising / trimming manufacturing the effect** | **ELIMINATED for the 4 speakers with un-denoised twins on `H:`.** Delta-of-deltas changes ≤5% against a 25% criterion. Chrisa, Elena, Giouli, Synovia had no shouted twins — for them this check **did not run**, and an unrun check is not a pass. |
| **Level normalisation** | **DISCOVERED and harmless.** Every shouted clip is normalised to exactly −3.31 dBFS while neutral sits at −9 to −21 dBFS. That is a pure gain change; every descriptor is gain-invariant and verified so by a scale-invariance test at import. |
| **Channel drift (microphone distance / gain)** | **NOT ELIMINATED, but weak.** Noise-floor spectral tilt moves −4.5 to +1.7 dB, **inconsistent in sign**, 2 of 8 speakers exceed a 3 dB criterion. A systematic distance change would give a consistent sign. Cannot be ruled out; cannot explain a consistent 8/8 effect. |

### Findings that survive, narrowly

1. **F0 rises under shouting: +11.3 semitones, 8/8 speakers.** Measured directly,
   not through a band ratio, so K2 does not apply. Still confounded with
   everything else about shouting, and still one studio and one instruction
   protocol.
2. **`h1_h2` rises +8.6 dB under FEAR, 8/8 speakers.** This one gets *stronger*
   under attack: round 5 shows F0 alone pushes `h1_h2` **down** by up to 7.7 dB
   over a comparable excursion, so the observed rise happens against the
   direction of the artifact. Fear's F0 delta is only +5.8 st.
3. **`cpp` drops −7.3 dB under whisper, 8/8.** Close to tautological — whisper is
   the absence of periodicity and `cpp` measures periodicity — but not artifactual.
4. **Timing measures under shouting** — `voiced_run_med` +0.30 s, `artic_rate`
   −1.66/s — are not band-means and are immune to K2. **But they lose 36% and 53%
   of their magnitude respectively on the duration-matched subset**, so much of
   what they report is clip length, which is itself partly a trimming artifact.

---

## My own methodological errors, retracted

**R1. The "× null band" effect sizes are inflated by construction and must not be
used.** The B0 null band is the standard error of a mean over ~680 phrases, which
shrinks as 1/√n. Dividing an effect by it produces numbers like "52× null" that
describe the sample size, not the magnitude or the audibility of anything. Every
"× null" figure I reported is meaningless as an effect size. The honest quantity
is the raw dB, and whether 11 dB of spectral tilt matters to any listener or any
detector is **completely unestablished by this work**.

**R2. I called an observed acoustic difference a "product specification" and a
"missing mechanism".** Neither is supported. What was measured is that two
recording conditions differ on some numbers. Nothing in this project shows that:

- moving those numbers makes speech sound more shouted;
- moving those numbers makes speech sound more human;
- any listener or any detector responds to them;
- speaker identity survives moving them.

**The chain `synthetic → intervention → more human → identity preserved` has zero
evidence at any link.** Calling a description of a difference a specification was
marketing, not measurement.

**R3. My first channel probe was wrong.** It compared absolute levels across
conditions and fired at 14.8 dB, condemning a result it had no power to condemn,
because every descriptor is gain-invariant. The corrected probe uses gain-invariant
band differences.

---

## The TTS arm is withdrawn entirely

`analyze_tts_gap.py` and its transfer ratios carry no evidential weight:

- **One usable speaker.** Giouli. Pan's own human baseline departs from the other
  seven (his shouting `hammarberg` is +1.5 in English and +13.9 in Greek where
  the others are −9 to −16), so his cells cannot test a specification he does not
  himself follow.
- **12 sentences per cell**, one reference clip, no repeated-generation control,
  so the model's own run-to-run variance is unmeasured and the "partial transfer"
  could be entirely that.
- **The descriptors it compares are the ones K2 just invalidated.**
- **Wrong engine.** The audio dramas run on Fish. This measured Chatterbox.
- Synthetic audio never passed through a microphone or a room, so every spectral
  band ratio differs for reasons unrelated to phonation.

---

## What comes next, cheapest first

**N1 — Fix the metric, then re-run the atlas. No new data.**
Replace band-mean descriptors with F0-invariant ones computed on the *spectral
envelope*: cepstrally smoothed or LPC envelope sampled at fixed frequencies, plus
harmonic amplitudes referenced to their own harmonic number rather than to a
fixed band. Re-run round 5 against the new descriptors as an acceptance test —
**a descriptor that moves when only F0 moves is rejected before it is used.**
Then recompute the atlas. Cost: hours, CPU. This decides whether anything about
vocal effort survives at all.

**N2 — The real-voice version of round 5. No new recording.**
Take real neutral clips, extract the spectral envelope, resynthesise at shouted
F0 with the envelope held fixed. Compare against real shouted speech at that F0
on the N1 descriptors. Cost: hours. Kill criterion: if resynthesised-neutral is
indistinguishable from real shouting, effort adds nothing beyond pitch and
Experiment B is over.

**N3 — Only if N1/N2 leave something standing: the intervention test.**
This is the first experiment that tests the actual hypothesis rather than
describing a difference.
- Apply a controlled DSP intervention to **human neutral** speech that moves only
  the surviving descriptor, by the measured amount.
- **(a)** Forced-choice listening test: is the modified clip judged more
  shouted/effortful than the unmodified one? If a filter cannot make human
  neutral speech read as shouted, the descriptor is an epiphenomenon and no
  post-processor built on it can work.
- **(b)** Score the modified clip against the speaker's enrollment centroid with
  `redimnet_M_vb2_ptn` — the instrument Experiment A validated. If identity does
  not survive, the product is dead regardless of (a).
- Human speech first, deliberately: if the intervention fails on real voices it
  cannot succeed on synthetic ones.
- Cost: DSP trivial; the listening panel is the real expense and there is no way
  around it.

**N4 — Only after N3 succeeds: the TTS arm done properly.**
Fish, not Chatterbox. 8 speakers. ≥100 sentences per cell. Neutral and shouted
references. **Plus a same-reference-twice control** to measure the model's own
generation variance, without which no transfer ratio has a denominator.

**Not next:** writing anything up, packaging, or publishing. There is currently
one narrow surviving finding (fear raises `h1_h2` against the direction of the
artifact) and a withdrawn headline.
