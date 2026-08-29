# PROTOCOL — Experiment A: what does a speaker encoder actually measure?

**FROZEN 2026-08-28, before any embedding was extracted.**
Manifest: `trials.jsonl`, seed `20260828`, built by `build_trials.py` rev 2.
No result had been computed when this document was written.

Amendments append below with a date. Nothing above the amendment line is edited.

---

## 1. Research question

**Which speaker encoder is a trustworthy measurement instrument for speaker
identity under expressive phonation — and how much of what it reports as
"identity drift" is actually language, content or duration?**

Not "which encoder is best." Not "is ECAPA bad." The deliverable is an
instrument validated for a specific downstream use: measuring whether a TTS
system preserves a speaker across expressive conditions.

## 2. Why this is not already answered

Golebiowska & Syga, arXiv 2604.20229 (2026), benchmark speaker verification on
**whispered** speech and report normal-vs-whispered EER 6.77% baseline / 5.27%
theirs, and whisper-vs-whisper 1.88% against ReDimNet-B2. **Whisper is
therefore a solved calibration condition here, not a novelty claim, and no
output of this experiment may say otherwise.**

That paper covers no other phonation type. **Shouting, angry, scared and happy
are open**, and they require a corpus with identical text across speakers and
conditions, which is the property this corpus has.

## 3. Hypotheses

- **H1** Encoders differ materially in how much genuine/impostor separation they
  retain under expressive phonation, beyond their VoxCeleb ranking.
- **H2** A substantial part of apparent cross-condition identity drift is
  explained by clip duration rather than phonation.
- **H3** Shouting degrades identity discrimination more than the emotional
  conditions (angry/happy/scared), because it alters phonation rather than only
  prosody.
- **H4** Spectral denoising changes the identity measurement more for whisper
  than for modal conditions.
- **H5 (secondary, Greek)** Cross-language degradation for the same speaker is
  substantial and comparable in size to a genuine impostor effect.

**Pre-registered expectation from the null control (already run, reported in
`DECISIONS.md`):** cross-language drift is largely NOT physiological — a
synthetic voice drifted as much as the human in 4 of 5 encoders. H5 therefore
tests an *instrument* property, not a speaker property.

## 4. Corpus, inclusion and exclusion

Source: `<CORPUS>\Dataset A1` and `Dataset A2` — the trimmed, spectrally
denoised copy. Preprocessing arm: `<CORPUS_ORIGINAL>`, same filenames
(verified 1359/1359 on a sample cell). **Originals are read-only; nothing is
written to any external drive.**

**Targets (8)** — hold all six conditions: Chrisa, Elena, Gianna, Giouli,
Synovia, Fotis, Pan (A1, English); Irini (A2, English).

**Impostor set = the 8 targets.** Fixed by design so the impostor population is
IDENTICAL in every condition. A varying impostor population would confound every
cross-condition comparison.

**Extended impostors (neutral cell only, reported separately, never pooled):**
I01, I04, I05, I06, I07, I08, I02.

**EXCLUDED — I09.** It is an OpenAI TTS voice, not a human (owner,
2026-08-28). A synthetic voice inside a human trial list measures the wrong
thing. It has its own null-variation control experiment.

**EXCLUDED — I03**, 34 in-band neutral clips against a 35 minimum. Recorded
in `trials_summary.md`. No substitution was made to disguise the gap.

## 5. Conditions

Neutral (enrollment + held-out test), Angry, Happy, Scared, Shouting, Whisper.

Whisper is the **calibration condition**: a published external number exists, so
if our whisper result is wildly unlike 6.77% the pipeline is suspect. Shouting
is the **question**.

## 6. Duration policy — a first-class variable

Measured on this corpus: neutral averages 1.4–1.9 s, shouting 2.5–3.6 s, and for
the SAME PHRASE shouting runs **+0.80 s** longer (angry +0.08, happy +0.16,
scared +0.38, whisper +0.41). Published ERes2NetV2 figures on Vox1-O are 0.61%
EER at full duration, 0.98% at 3 s, **1.48% at 2 s** — EER more than doubles
across exactly the range this contrast straddles.

**Analysis A** admits only clips in **1.8–3.2 s**.

**DECLARED TRADE-OFF, not solved:** neutral's median is ~1.14 s, so analysis A
samples neutral's *upper tail* while shouting's median sits inside the band.
Duration matching removes one bias and introduces a representativeness one.
This is why analysis B exists and why neither is reported alone. **No output may
claim that duration matching solved the confound.**

## 7. Content policy

**Analysis A** — content free to vary; duration matched.
**Analysis B** — phrase-matched: the same phrase id in neutral and in the
condition, and impostors say the *same phrase* in the *same condition*. Content
is held exactly constant and duration is recorded per trial as `sec_delta`, to
be reported as a covariate, never removed.

## 8. Enrollment

**Neutral only, held out from all testing.** 40 clips per speaker where
available (Irini 40/36, I04 40/34). Adaptive floor 20 enrol + 15 test — a
fixed 80-clip rule silently deleted Irini in revision 1. Enrollment paths are
recorded in `enrollment.json` and excluded from every test pool by path.

Rationale: this is the realistic deployment case. A system enrols someone calm,
then they shout at the microphone.

## 9. Trial construction

    genuine  : speaker S, condition C   vs  S's neutral enrollment centroid
    impostor : speaker T != S, cond C   vs  S's neutral enrollment centroid

**Both analyses compute the same quantity** — test clip against the speaker's
held-out neutral centroid. A and B differ only in how test clips are SELECTED.
(Revision 1 scored A against a centroid and B pairwise; that is two different
quantities presented side by side, and it is the same error made earlier in the
day-one identity measurement.)

Counts, identical across conditions in analysis A: **320 genuine, 448 impostor**.

**Analysis G (secondary, Greek, never pooled into the main estimate):** Giouli
and Pan only. Three trial types per condition — genuine (80), impostor, the
other Greek speaker (80), and **same speaker in English (80)**. If an encoder
scores that third type as an impostor, it is tracking language, not identity.

## 10. Preprocessing arms

Every trial with a twin on `<CORPUS_ORIGINAL>` is scored twice: denoised and
original. **10,773 of 11,935 trials** carry a twin. Tests H4. The whisper
literature reports noise affects whispered speech more than modal speech, so
denoising cannot be assumed neutral across conditions.

## 11. Encoders — identical audio, identical loader

| id | source | params | licence | dim |
|---|---|---|---|---|
| `ecapa` | speechbrain/spkrec-ecapa-voxceleb | 20.80 M | Apache-2.0 | 192 |
| `campplus` | Chatterbox `s3gen.pt speaker_encoder` | 6.85 M | MIT | 192 |
| `redimnet_b2` | torch.hub IDRnD/ReDimNet b2/ptn/vox2 | 5.07 M | MIT | 192 |
| `redimnet_b6` | torch.hub IDRnD/ReDimNet b6/ptn/vox2 | 15.02 M | MIT | 192 |
| `redimnet_b6_lm` | torch.hub IDRnD/ReDimNet b6/ft_lm/vox2 | 15.02 M | MIT | 192 |

All take raw 16 kHz mono waveform and emit 192 dimensions, loaded by one code
path (`encoders.py: load_wav16`), which removes preprocessing asymmetry.

`campplus` is **mandatory**: it is the encoder Chatterbox uses internally, so it
is the only member of the panel whose verdict transfers to the TTS result.
`ecapa` is the **incumbent under audit**, not a favourite.

**Declared and excluded:** ERes2NetV2 (WeSpeaker; no clean Python API, ONNX or
recipe-shell integration, CC-BY-4.0) and WavLM-based SSL encoders (heaviest,
different input pipeline). The panel already spans 5–21 M parameters and three
architecture families. **WavLM is held in reserve as a tiebreak** if the panel
disagrees in a way the four cannot resolve. Adding either later is an amendment,
recorded below, and requires re-running the frozen trials unchanged.

## 12. Metrics

**Primary: EER and d-prime.** Cosine scales are not comparable between encoders;
a raw similarity comparison across the panel is meaningless and is not reported
as a headline.

    d' = (mean_gen - mean_imp) / sqrt((var_gen + var_imp)/2)

**Supporting only:** similarity distributions, per-condition means.

**Bootstrap:** 2000 resamples, **stratified by speaker**, percentile 95% CIs.
Resampling trials independently would understate uncertainty because trials
share speakers and clips.

**Comparisons:** encoder x condition, and paired encoder differences on the same
trials (the panel scores identical trials, so differences are paired).

## 13. Per-speaker reporting

**Every speaker is reported separately, always.** No aggregate may hide a
speaker. Speakers who perform a condition weakly are the informative cases, not
noise to be averaged away. Where a speaker lacks a condition, the missingness is
printed; data is never substituted to make the design look balanced.

## 14. Missing-data policy

Report, never impute. Every exclusion appears in `trials_summary.md` with
speaker, condition, stage and reason. A clip that fails to embed is recorded as
a failure and dropped from that encoder's trials, and the count is reported per
encoder.

## 15. What would falsify the interesting result

- If all five encoders rank conditions identically with overlapping CIs, then
  encoder choice does not matter for this use and **H1 fails**. That is a
  publishable negative and it must be reported as one.
- If the duration-matched (A) and phrase-matched (B) analyses disagree in
  direction, no claim about phonation may be made from either alone.
- If the original-audio arm reverses a conclusion, the denoised copy is
  unsuitable for identity work and that becomes the finding.

## 16. Reproducibility

Seed `20260828` throughout. Environment and exact rebuild commands are in
`CLEANUP.md`. Software: torch 2.10.0+cu128 (sm_120), speechbrain 1.1.1,
chatterbox-tts 0.1.7, numpy 1.26.4, Python 3.11, RTX 5080 16 GB / 31 GB RAM,
Windows 11. Embeddings cached to `emb_cache/` keyed by the exact path list.

## 17. Standing constraints

- **No training anywhere in this experiment.** Inference only.
- **Chatterbox is not modified.**
- Day-one Chatterbox/ECAPA results stay frozen as **preliminary, ECAPA-based**,
  and are re-run only after an encoder is validated. They are preserved, never
  deleted, as historical preliminary results.
- A modern encoder winning here does **not** license a claim that it is
  universally better. The conclusion is scoped to: *the more trustworthy
  measurement instrument for this corpus and this question.*

---

## AMENDMENTS

*(none yet — append below with a date; never edit above this line)*
