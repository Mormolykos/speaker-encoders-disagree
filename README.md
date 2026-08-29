# Speaker encoders disagree

**Fourteen speaker-verification encoders, identical trials, expressive speech.
The equal error rate spans 0.047 to 0.233 — a five-fold difference produced by
nothing but the choice of encoder.**

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.22158030-blue)](https://doi.org/10.5281/zenodo.22158030)
[![data](https://img.shields.io/badge/trials-11%2C935-informational)](data/)
[![licence](https://img.shields.io/badge/code-MIT-green)](LICENSE)

This repository holds the score tables, the analysis code and the full decision
record behind the paper. The audio cannot be released. **Everything downstream
of the audio can be, and is** — which means every statistic in the paper can be
recomputed here, by anyone, from a CSV.

---

## The question

Enrol a speaker on neutral speech. Then ask the encoder to recognise them while
they shout, whisper, or are frightened. Does speaker identity survive a change
in how the voice is being used?

Eight speakers each recorded **the same 1,360 sentences** in six states —
neutral, happy, angry, scared, shouting, whisper. Because the words are held
constant while phonation varies, the design separates *what is said* from *how
it is said*. Most emotional-speech corpora use different sentences per emotion,
so a model can learn angry vocabulary instead of angry delivery. This one cannot
make that mistake.

11,935 trials, frozen in writing before any model was loaded. Every encoder
scored the identical list, so every comparison is paired.

## What was found

**1. Encoder choice changes the answer.** Pre-registered as H1. EER 0.047 to
0.233 on identical audio; **29 of 91** pairwise comparisons survive
Holm–Bonferroni correction over the full pairwise family.

**2. CAMPPlus has the highest error of the fourteen — 13 of 13 comparisons
survive correction.** Every speaker, every condition, no exception. It is the
most robust result in the project. Pooled over the five expressive conditions
the margin runs from **+0.087 [+0.064, +0.127]** against ECAPA-TDNN to
**+0.185 [+0.150, +0.215]** against the lowest-error encoder in the panel.

The mechanism is the useful part. Its genuine scores are unremarkable; **its
impostor scores are the problem.** CAMPPlus places different people at cosine
**0.28–0.34**, where ECAPA-TDNN and ReDimNet place them near **0.034** on the
same audio. That is a compressed embedding space, and it shows up even at
neutral. Expressive speech does not cause it — it makes it visible.

**3. Size does not order the panel.** Spearman ρ(parameters, expressive EER) =
**+0.135** over 14 encoders — no ordering, and if anything the wrong sign. The
20.8 M model ranks 13th of 14. A 4.81 M model ranks 1st. Published VoxCeleb1-O
position does not transfer either.

**4. Spectral denoising does not distort the measurement.** A pre-registered
negative: |ΔEER| ≤ 0.039 across 10,765 twinned trials, and whispered speech —
the condition where removing aspiration noise was the worry — is among the
*least* affected.

## What this does not show

Stated here rather than at the bottom, because a reader's first move is to look
for it:

- **Nothing about any TTS system's output quality.** What was measured is an
  encoder in isolation on human recordings. That Chatterbox conditions on
  CAMPPlus is a verified fact about its code, not a measurement of its audio.
  Whether a less separable conditioning vector costs the generated speech any
  fidelity is a different experiment, and it has not been run.
- **Eight speakers**, one studio, one recording chain. Every claim is scoped to
  eight people.
- **Enrolment and test share a recording session.** Absolute error rates here
  are therefore optimistic and are **not** comparable to VoxCeleb figures. Only
  the relative comparison between encoders on identical trials is licensed.
- **Architecture is fully confounded with training corpus.** No released
  checkpoint crosses the two families, so "the larger-speaker-count corpus
  helps" and "that architecture family is better" are equally consistent with
  every number here. Separating them requires training.
- The emotional states are **acted**, not elicited.

## Ten retractions

[`docs/DECISIONS.md`](docs/DECISIONS.md) is the honest part of this repository
and probably the most useful thing in it. It records every claim that was made
and then withdrawn, with the measurement that killed it — including the ones
that were the headline at the time.

A sample:

- **An 11.7 dB spectral effect, measured with an instrument whose artifact
  budget is 12.09 dB.** Sweeping F0 with the spectral envelope held exactly
  fixed moves the descriptor further than the claimed effect. It was never a
  measurement. The fix, [`gate_f0.py`](code/extraction/gate_f0.py), now runs
  *before* analysis and refuses a descriptor until its F0 artifact budget is
  known — and it proved its own sensitivity by rejecting two of the
  replacements written to satisfy it.
- **"Shouting does not transfer."** Judged on RMS after the analyser had
  peak-normalised every clip, so the figure was crest factor. Caught by ear
  before the measurement caught it.
- **"The 4.81 M model beats every other encoder."** Post-hoc leader selection.
  It survives as an argmin — selected in 89.4% of speaker resamples and leading
  all eight leave-one-speaker-out refits — but after correction it is separated
  from only 7 of 13. The defensible wording is *lowest observed error*.
- **A tie-break in the EER estimator.** `argmin` returns the first minimiser —
  the lower threshold, not the balanced operating point. Invisible at unit
  weights, common under the integer speaker multiplicities a vertex bootstrap
  actually runs at. Fixing it moved one comparison across the Holm threshold,
  28 → 29 of 91. The correction favoured the paper, which is why it was
  published rather than left: a report about what happens when an instrument is
  wrong cannot carry a number produced by a wrong instrument.

The standing rule that came out of it, paid for three times: **validate the
instrument before measuring with it.**

## Reproducing the numbers

Verified in a clean virtual environment with nothing but the three packages
below — no GPU, no torch, no audio.

```bash
pip install -r requirements.txt
cd code
python integrity_pass.py     # the full statistical pass: vertex bootstrap,
                             # B = 20,000, declared families, Holm step-down
python analyze_final.py      # paired encoder comparisons
python analyze_trials.py     # per-condition and per-speaker breakdown
python audit_integrity.py    # design audit: leakage, balance, duration band
python analyze_d.py          # Experiment D — enrolment composition
python tiebreak_check.py     # the estimator defect, measured where it lives
python make_figures.py       # figures 1-4
```

`integrity_pass.py` opens by checking its own weighted EER estimator against
`spkproof.panel.equal_error_rate` and agreeing to **0.00e+00** on all fourteen
encoders. If that check fails, nothing after it is worth reading.

### What that run actually produces

Run from the tables in this repository, in a fresh virtual environment, the
analyses regenerate their committed results in [`docs/`](docs/) **line for
line** — `RESULTS_A.md`, `RESULTS_FINAL.md`, `RESULTS_D.md` and
`INTEGRITY_RUN.md`, including 29 of 91 surviving Holm, the leader selected in
89.4% of resamples, and CAMPPlus at +0.185 [+0.150, +0.215]. All four figures
regenerate too.

**One script does not match its committed output, and it should not.**
[`docs/TIEBREAK.md`](docs/TIEBREAK.md) is the record of the estimator defect
*as it was found* — it reports the panel at 28 of 91 and "decisions that change:
0". Re-running `tiebreak_check.py` today reports **29 of 91** and **one changed
decision**, because the defect it documents was subsequently fixed in
`integrity_pass.py`. That is the correction described in
[`docs/DECISIONS.md`](docs/DECISIONS.md), where the check that first missed it
is described as "aimed one step short": it compared estimators against the
existing survivor counts instead of recomputing the Holm thresholds, and a
comparison sitting 3×10⁻⁴ from a threshold is invisible to any test that does
not recompute it. The stale file is kept rather than regenerated because
`DECISIONS.md` cites it, and a record of a mistake that has been quietly updated
to look correct is worth nothing.

### Statistical procedure

The trial list is a directed graph on 8 speakers: genuine trials are the
self-loops, impostor trials the 56 ordered edges. The independent unit is the
**speaker**, who sits on both sides — so the resample is the **vertex bootstrap**
(Snijders & Borgatti 1999): draw the 8 vertices with replacement, take the
induced sub-multigraph, weight the impostor edge (e→t) by *mₑ·mₜ*. A speaker not
drawn contributes to neither side.

The earlier scheme resampled enrol speakers only, which dropped a speaker as an
enrollee and left them in as an impostor. Correcting it widened the marginal
intervals (median ratio 1.11, max 1.58) and **cost two published claims**. Paired
differences were almost unaffected — both encoders in a pair score the same
shared impostor clips, so the dependence cancels in the difference.

## What is here

| | |
|---|---|
| [`data/`](data/) | the score tables — 11,935 trials × 14 encoders, and Experiment D's 3,616 |
| [`code/`](code/) | analyses that run against `data/` with no audio |
| [`code/extraction/`](code/extraction/) | embedding, descriptor and attack code — documents method, needs the corpus |
| [`docs/`](docs/) | frozen protocols, results, audits, and the full decision record |
| [`paper/`](paper/) | the paper, as published |
| [`figures/`](figures/) | figures 1–4 |
| [`prepare_release.py`](prepare_release.py) | how this tree was built from the private working folder |

## What is not here, and why

**The audio.** A private, rights-cleared corpus recorded under signed contracts.
It cannot be released, and that is a real limit on reproducing this work — not
one worth papering over.

**The embedding cache.** An embedding is derived biometric data and supports
re-identification in a way a cosine score does not. Excluded deliberately.

**Corpus file paths.** Each filename embeds the sentence spoken, so publishing
11,935 paths would publish a private 1,360-phrase script. Paths were replaced by
an opaque `clip_id` of the form `Speaker/Language/Condition/NNNN` — verified 1:1
with the original paths across all 10,964 recordings, so every check that turned
on clip identity still runs. The enrolment-leakage audit in
[`audit_integrity.py`](code/audit_integrity.py) is one of them.

**The impostor pool's names**, which the paper never published either. They
appear as `I01`–`I09`. The eight target speakers keep the given names the
published paper already uses, so this repository and the paper line up.

[`prepare_release.py`](prepare_release.py) is the script that did all of that.
It is in the repository on purpose — "anonymised" is a claim, and a reader is
entitled to read the transform rather than take it on trust. It ends in a scan
that fails the build if a corpus path, a sentence, an impostor name or a
credential survived anywhere in the tree.

## Related

- **[`spkproof`](https://github.com/Mormolykos/spkproof)** — `pip install spkproof`.
  The evaluation library: EER and d′ on a score table, plus the trial-design
  checks that catch duration confounding, impostor-pool drift and enrolment
  leakage. It reads a score table, so it runs against your own recordings
  without any of mine.
- **[`ttsproof`](https://github.com/Mormolykos/ttsproof)** · **[`trainproof`](https://github.com/Mormolykos/trainproof)** — the same idea applied to synthesis output and to training data.

## Citing

```bibtex
@misc{gkilis2026speakerencoders,
  author  = {Gkilis, Panagiotis},
  title   = {Speaker encoders disagree under expressive speech:
             a fourteen-encoder benchmark on a parallel emotional corpus},
  year    = {2026},
  doi     = {10.5281/zenodo.22158030},
  url     = {https://doi.org/10.5281/zenodo.22158030}
}
```

The concept DOI above always resolves to the newest version.

## Contact

**Panagiotis Gkilis** — BedVibe Studios
· [bedvibe@bedvibe.studio](mailto:bedvibe@bedvibe.studio)
· [ORCID 0009-0007-3805-170X](https://orcid.org/0009-0007-3805-170X)
· [github.com/Mormolykos](https://github.com/Mormolykos)

Open to research and engineering work in speech, speaker modelling and ML
evaluation. Questions about the method, disagreements with the statistics, or a
request to run a specific comparison are all welcome — open an issue or write.

If you maintain a system that conditions on a speaker encoder and want the same
benchmark run against your own recordings, say so. It reads a score table.

## Licence

Code is MIT ([`LICENSE`](LICENSE)). The score tables in [`data/`](data/) are
CC BY 4.0 ([`data/LICENSE`](data/LICENSE)). The paper is under the licence of its
Zenodo record.
