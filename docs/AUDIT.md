# Skeptical audit — Experiment A

**2026-08-28. Written against the files and a verification run
(`audit_integrity.py`, `audit_integrity.log`), not from recollection.**

This is an adversarial assessment. Where the work is weak it says so.

---

## 1. What was actually done

**Question.** Which speaker encoder is a trustworthy measurement instrument for
speaker identity under expressive phonation, and how much of apparent identity
drift is language, content or duration?

**Corpus.** Private. 8 target speakers (7 from set A1, 1 from A2), English,
studio-recorded, 48 kHz, rights-cleared. Each produces the **same 1,360-sentence
script** in six states: Neutral, Happy, Angry, Scared, Shouting, Whisper.
A synthetic voice (OpenAI TTS) recorded through the same pipeline serves as a
null control; it is excluded from all human trials.

**Trials.** 11,935 frozen. Analysis A (primary, duration-matched 1.8–3.2 s):
320 genuine / 448 impostor **in every condition, identical impostor speaker set
(verified)**. Analysis B (phrase-matched, duration as covariate). Analysis G
(Greek, 2 speakers, secondary, never pooled).

**Enrollment.** Neutral only, 40 clips/speaker, held out. Verified: **zero
leakage** into any test set.

**Encoders.** 14 checkpoints: ECAPA-TDNN (20.8 M), CAMPPlus (6.85 M, extracted
from Chatterbox), ReDimNet b2/b3/b5/b6/b6-lm/b3-ptn/b5-ptn (3.23–15.02 M,
VoxCeleb2), ReDimNet2-b6 (12.39 M, VoxCeleb2), ReDimNet M/S × ptn/ft_mix
(3.15–4.81 M, VoxBlink2). All consume raw 16 kHz mono through one loader and
emit 192-d.

**Frozen before measurement:** trial manifest, seed 20260828, `PROTOCOL_A.md`
including hypotheses and a falsification clause.

**Changed during the investigation:** the encoder panel grew 5 → 7 → 12 → 14.
The trials did not change; every encoder scored the identical frozen list.

**Pre-specified vs exploratory.** Pre-specified: the trial design, duration
policy, enrollment, EER/d′ with speaker-stratified bootstrap, per-speaker
reporting, the falsification clause. **Exploratory:** the corpus comparison, the
fine-tuning comparison, and the choice of which encoders to add. The
fine-tuning *interpretation rule* was fixed before its deciding data — the
comparison itself was not pre-registered.

```
1,360-sentence script
   │
   ├─ 8 speakers × 6 states ──► duration filter 1.8–3.2 s
   │                              │
   │                              ├─ enrollment: 40 neutral clips/speaker (held out)
   │                              │        └─► centroid per speaker
   │                              └─ test clips
   │                                   ├─ genuine  : same speaker  (320/condition)
   │                                   └─ impostor : other 7 targets (448/condition)
   │                                              │
   │                              cos(test, centroid) ──► 14 encoders, identical trials
   │                                              │
   │                              EER, d′, paired bootstrap over speakers
   │
   └─ synthetic voice ──► null-variation control (separate)
```

---

## 2. Results by evidential strength

### A. Strongly established

**A1. `redimnet_M_vb2_ptn` (4.81 M) has lower expressive EER than all 13
others.** All 13 paired intervals exclude zero, ranging +0.011 [+0.001, +0.020]
to +0.185 [+0.136, +0.230]. 8 speakers, 4,604 analysis-A trials, paired
bootstrap 3,000 resamples stratified by enroll speaker. Comparison genuinely
paired (identical trials). **Not pre-specified** — the leader was identified
after seeing marginal estimates, then tested against everything.
*Limitation:* leader selection is post hoc; see §3.

**A2. CAMPPlus has the highest EER of the 14.** Every pairing excludes zero;
highest for **every speaker** and **every condition** without exception.
+0.087 [+0.058, +0.131] against ECAPA. This is the most robust finding in the
work — it survives per-speaker and per-condition disaggregation, so it is not
an artifact of pooling.

**A3. Regime-matched corpus comparisons.** Same parameter class, same training
regime (pretrain-only), different corpus: −0.037 [−0.065, −0.013] and
−0.086 [−0.115, −0.041]. Plus a cross-size result: 3.15 M VoxBlink2 beats
7.66 M VoxCeleb2, −0.025 [−0.040, −0.006]. **Exploratory, not pre-registered.**

**A4. Neither parameter count nor VoxCeleb rank orders the panel.** Descriptive
and unambiguous: 20.8 M places 13th/14; the best published VoxCeleb figure
places 8th.

**A5. Duration does not explain the condition effect.** Analyses A and B agree
in ordering and direction. Verified: all analysis-A clips inside the band, and
genuine/impostor median durations differ by ≤0.04 s within every condition.

**A6. Spectral denoising does not materially change the measurement.** |Δ EER|
≤ 0.039 across 10,765 twinned trials; whisper among the least affected. A clean
pre-registered negative (H4 falsified).

### B. Suggestive only

**B1.** Matched-size pair 3.15 M vb2+ vs 3.23 M vox2/ft: −0.018 [−0.048, +0.002].
**B2.** All five pretrain-vs-fine-tuned pairs individually.
**B3.** Synthetic voice more self-consistent within language than the human
(0.702 vs 0.537, 5/5 encoders) — n = 1 human, 1 synthetic voice. Directionally
consistent but a single pair of individuals.

### C. Descriptive only

**C1.** Condition ordering (shouting hardest for weak encoders; level with
whisper for strong ones). No interval computed on the interaction.
**C2.** Between-speaker spread with the leading encoder: 0.004 (Gianna) to
0.096 (Elena) — a 24× range across 8 people.
**C3.** Analysis G: identity survives a language change (0.458 same-speaker-EN
vs 0.034 impostor, redimnet_b6, whisper). Two speakers. Not generalizable.

### D. Withdrawn / false

**D1.** "Shouting does not transfer" — judged on RMS after peak normalisation.
**D2.** "Emotion costs no extra identity" — human scored pairwise, model scored
to a centroid; produced a score above a pairwise ceiling.
**D3.** "A language change costs almost as much as changing the person" — killed
by the synthetic null control and then by analysis G.
**D4.** "Encoders differ decisively" (from overlapping marginal CIs) — wrong
test for paired data, in both directions.
**D5.** "VoxBlink2 universally beats VoxCeleb2" — groups overlap; 15.02 M
VoxCeleb2 models beat both 3.15 M VoxBlink2 models.
**D6.** "Fine-tuning costs expressive robustness" — direction reverses by
corpus, 2/2 vs 0/3.

---

## 3. Hostile review

**The leader was chosen after looking.** A1 tests `redimnet_M_vb2_ptn` against
everything *because it had the lowest marginal estimate*. That is a winner's-curse
setup: the selected maximum is biased, and its margin over the runner-up
(+0.011 [+0.001, +0.020] against its own sibling) is the kind of interval that
selection inflates. **The honest version of A1 is "among the lowest-error
encoders", with only the large gaps (vs ECAPA, CAMPPlus, b2) safe.**

**Architecture is fully confounded with corpus.** Every VoxBlink2 checkpoint is
M or S; every VoxCeleb2 checkpoint is b-series or ReDimNet2. **No released
checkpoint crosses the two.** A3's "regime-matched" comparison therefore
matches size and regime but *not architecture family*. The claim
"training-corpus speaker diversity is associated with lower error" is
indistinguishable from "the M/S architecture family is better under phonation".
**This is the single largest weakness in the paper and it cannot be fixed
without training.** The paper must say M/S-vs-b-series is an equally consistent
explanation.

**Multiple comparisons.** ~49 intervals at α = 0.05, **no correction**.
Expected ~2.5 false positives under a global null. A2 and A3's large effects
survive any reasonable correction; the +0.011 and −0.018 class do not. Bonferroni
at 49 comparisons requires α ≈ 0.001, and several "established" results would
become suggestive.

**Trial dependence is understated.** Verified: **each of the 8 speakers serves
as impostor under 7 different enroll speakers.** The same clips recur across
enrollment identities. Resampling enroll speakers does not decorrelate the
impostor side, so the effective sample is smaller than the bootstrap assumes and
**the intervals are probably too narrow.** A speaker-pair-level or block
bootstrap would be more honest. This affects every interval in the work.

**Eight speakers is very few.** Published speaker-verification evaluations use
hundreds to thousands. Eight cannot support a claim about encoders in general;
it can support a claim about these eight people.

**Same-session enrollment.** Enrollment and test come from one recording
session, so channel, microphone, room and vocal state are shared. This makes the
task easier than any deployment scenario — visible in the near-zero neutral EERs
— and could interact with condition, since a system that keys on channel would
look artificially good at neutral.

**Impostor construction is same-corpus, same-session, 7 speakers.** Real systems
face impostors from other channels and demographics. Our EERs are not comparable
to VoxCeleb figures and must never be quoted as if they were.

**EER on 320/448 trials per cell is coarse.** Its resolution is roughly one
trial, ~0.3%. Differences of 0.003 (the b6 fine-tuning pair) are near the
granularity of the metric.

**Checkpoint selection.** We used what `torch.hub` exposes. b0, b1, b4 and
ReDimNet2's other sizes were not run. No pre-registered rule governed which
checkpoints entered the panel.

**Was preprocessing controlled?** Yes — verified, and A6 shows it does not
matter here. This one survives.

**Is "corpus diversity" causal?** **No.** It is an association, in observational
data, over checkpoints trained by third parties with unknown recipes,
confounded with architecture. Nothing here supports a causal claim.

---

## 4. Statistical integrity

**EER implementation.** `spkproof.panel.equal_error_rate` sweeps every observed
score as a threshold; FRR counts genuine strictly below, FAR counts impostor at
or above; it selects the minimum |FRR − FAR| and reports (FRR+FAR)/2. Correct.
A defect in an earlier version — comparing the gap against the running EER
rather than the running gap — was found and fixed with a regression test.
The vectorised copy in `analyze_final.py` is checked against the reference on
50 random cases at import, tolerance 1e-9.

**Are the comparisons paired?** **Yes, genuinely.** `paired_diff_ci` draws one
speaker resample and computes both encoders' EER on that same resample, then
takes the difference. Verified in code.

**Is speaker dependence handled?** **Partially, and this is a real defect.**
Resampling is by enroll speaker only. Item 7 of the integrity run shows every
speaker also appears as an impostor under 7 other enroll speakers, so impostor
trials are shared across resampling units. **Intervals are likely optimistic.**

**Leakage.** Verified zero: no test clip is an enrollment clip (item 1), and no
speaker is tested on their own enrollment material (item 2). Labels match
identity in all 11,935 trials (item 3).

**Selection of favourable subsets.** None found. All 14 encoders have **zero**
missing scores on the identical 4,604 analysis-A rows (item 6); the impostor
speaker set is identical in all six conditions (item 4); trial ratios are
constant at 1.40 (item 5).

**Denominator/filter errors.** None found. All analysis-A clips lie inside the
declared duration band (item 9), and genuine/impostor durations are matched
within 0.04 s per condition (item 10) — so duration cannot drive the
genuine/impostor separation.

**Were falsification rules fixed in advance?** Mixed. `PROTOCOL_A.md` §15 was
frozen before extraction. The fine-tuning interpretation rule was written into
the script before its deciding data. **The corpus and fine-tuning comparisons
themselves were exploratory** and must be labelled as such.

---

## 5. Reproducibility

**Already reproducible by us:** everything. Frozen manifest, seed, cached
embeddings, scripts, environment spec with the three landmines documented
(torch pin, setuptools/pkg_resources, torchcodec).

**Reproducible from public checkpoints:** the encoder side entirely. All 14 are
public; 12 are MIT.

**Dependent on our private corpus:** the trials, the audio, every number.
**An external researcher cannot reproduce any result in this paper.** This is
the central reproducibility limitation and no amount of code release fixes it.

**Proprietary infrastructure:** none. Consumer GPU, open packages.

**Missing documentation:** per-speaker demographics; recording-session details;
the exact TTS model and settings behind the synthetic control; a datasheet.

**Suitability.** Technical report: yes. arXiv preprint: yes, with the
architecture/corpus confound and the 8-speaker limit stated in the abstract.
Peer review: **weak** at a speaker-recognition venue — 8 speakers, private data,
no causal claim, confounded comparison. A workshop or a dataset/benchmark track
is the realistic target. Industry research report: yes, and this is the best
fit.

---

## 6. Actual scientific contribution

| candidate | verdict |
|---|---|
| Expressive/phonatory robustness differs between encoders | **KNOWN.** Degradation under whisper and emotion is documented; Golebiowska & Syga (2604.20229, 2026) benchmark encoders under whisper directly. |
| Leaderboard performance does not predict expressive robustness | **KNOWN BUT USEFUL CONFIRMATION.** Benchmark-to-domain transfer failure is a standard result across ML. The specific demonstration on 14 checkpoints with matched trials is a useful concrete instance, not a new idea. |
| Training-corpus diversity matters at matched size/regime | **POTENTIALLY NOVEL, HEAVILY QUALIFIED.** The VoxBlink2 authors already report ~43% EER reduction from their data on standard benchmarks, so "more speakers helps" is established. That it *also* helps under expressive phonation, at matched size and regime, is a modest extension — and it is confounded with architecture family. |
| A small model outperforms much larger ones | **KNOWN.** Parameter count has not tracked SV performance for years. |
| The encoder inside a widely used TTS performs poorly here | **POTENTIALLY NOVEL AND PRACTICALLY USEFUL.** Not, to our knowledge, published. Narrow — one system, one corpus, 8 speakers — but directly actionable and the most robust result we have. |
| Fine-tuning costs expressive robustness | **NOT A CONTRIBUTION — tested and withdrawn.** |
| A synthetic voice as a null-variation control | **POTENTIALLY NOVEL AS METHOD.** Recording a TTS voice through the identical pipeline to bound instrument noise is a design idea worth describing; n = 1 makes it a proposal, not a result. |

**Honest summary: the individual findings are mostly confirmations in a new
setting. The distinctive asset is the corpus design, not any single number.**

Literature that would need checking before submission (not asserted): work on
speaker verification under emotional speech; Lombard/vocal-effort speech
recognition; the VoxBlink2 paper's own data-scaling claims; anti-spoofing work
on synthetic-speech variance. **No citations invented here.**

---

## 7. The dataset

**Do not call it large. It is 8 speakers.** Its value is control, not volume.

*Genuinely valuable:*
- **Identical text across every speaker and condition.** This is the property
  most emotional-speech corpora lack, and it removes the lexical confound
  outright. It is the reason this data can ask the question at all.
- Six phonatory/emotional states from every target speaker.
- Studio-clean, 48 kHz, rights-cleared with signed contracts — genuinely scarce.
- A synthetic voice through the same pipeline: a null-variation arm.
- Two speakers in two languages, enabling a within-speaker cross-language check.

*Limits, and they are severe:*
- **8 speakers.** No claim about encoders in general; no demographic
  generalisation; no subgroup analysis. The 24× per-speaker spread (0.004–0.096)
  shows individual variation dominates, and 8 draws cannot characterise it.
- **Same-session enrollment and test.** Channel and vocal state are shared;
  absolute error rates are optimistic and not comparable to public benchmarks.
- Emotions are **acted**, not elicited. Acted shouting may differ acoustically
  from spontaneous shouting.
- One recording setup, one language for the main analysis.
- Private, so no external replication.

---

## 8. spkproof as software

**What it is:** a dependency-free Python library and CLI with three commands —
`check-f0` (measurement contamination), `check-design` (trial-list faults),
`compare-encoders` (encoder panel with tie warnings). 78 tests pass. Version
0.2.0, versions agreed across `pyproject.toml` and `__init__.py`, README matched
to actual behaviour.

**Strengths.** The dependency-free design is a real and unusual virtue — it
reads tables a study already has. The rules encode specific, checkable failures
rather than vague advice. The tie warning, which refuses to name a winner when
intervals overlap, is the best thing in it and fired against its own author.
Every rule traces to an error it actually caught.

**Weaknesses.**
- The `compare-encoders` overlap test is the **conservative marginal test**, not
  the paired test the analysis itself uses. It is therefore weaker than the
  method the same project argues for. This is an inconsistency worth fixing.
- Thresholds (1.3/1.6 duration ratio, 0.20 short-clip spread, 1.5 ratio spread)
  are asserted, not derived or calibrated.
- No external user has run it. Zero field validation.
- `check_design` cannot detect the dependence problem found in §4.
- Bootstrap is unstratified beyond speaker; no block resampling.

**Is 0.2.0 release-ready?** Technically yes — it installs, runs, is tested and
documented. **Scientifically it is version 0.2 of an idea**, and the README
should not imply more. **78 passing tests say the code does what it says. They
say nothing about whether the thresholds are right.**

**To be credible externally:** a worked example on a public dataset, calibration
evidence for each threshold, the paired test added to `compare-encoders`, and at
least one independent user.

---

## 9. Credibility to an outside company

**What a serious researcher would find impressive:**
- Six claims withdrawn in one day, each recorded with the evidence that killed
  it. That discipline is rare and immediately visible.
- A frozen trial manifest, written before any model loaded, with a falsification
  clause that actually fired.
- An integrity audit that verifies leakage, balance and completeness in code.
- Catching one's own statistical error (marginal vs paired) and correcting the
  conclusions in both directions.
- A corpus property most labs cannot buy: identical text across speakers and
  conditions, plus a synthetic control.

**What would make them cautious:**
- 8 speakers.
- Private data — nothing externally reproducible.
- The architecture/corpus confound left unresolved.
- Exploratory analyses presented alongside pre-registered ones.
- No peer review, no external replication, no prior publication in this area.
- A tool at 0.2.0 with no users.

**Net read:** *"An unusually rigorous small independent project with a genuinely
well-designed private corpus, findings that are mostly careful confirmations,
and one narrow practically-useful result. Methodology stronger than the
results."*

---

## 10. Scorecard

| axis | score | justification |
|---|---|---|
| Scientific methodology | **7/10** | Frozen protocol, falsification clause, six documented retractions. Loses points for exploratory analyses presented near pre-registered ones and post-hoc leader selection. |
| Statistical rigor | **5/10** | Paired bootstrap is the right tool and correctly implemented. But speaker dependence is under-modelled (intervals likely too narrow), no multiple-comparison correction across ~49 intervals, and the leader was selected then tested. |
| Dataset quality | **7/10** | Parallel text and the synthetic control are excellent. 8 speakers, same-session, acted emotions cap it. |
| Experimental control | **8/10** | Identical trials, verified zero leakage, matched durations, fixed impostor pool, preprocessing arm. Among the strongest aspects. |
| Reproducibility | **4/10** | Internally excellent; externally impossible. Private corpus is decisive. |
| Novelty | **4/10** | Mostly confirmation in a new setting. The CAMPPlus result and the null-control method are the novel parts, both narrow. |
| External validity | **3/10** | 8 speakers, one session, one setup, acted emotions, same-corpus impostors. |
| Software quality | **6/10** | Clean, tested, dependency-free, honest. Uncalibrated thresholds, no users, weaker test than the project's own method. |
| Research-engineering credibility | **8/10** | Environment landmines documented, embeddings cached and keyed, memory guard, integrity audit in code. This is the strongest axis. |
| Industry credibility | **6/10** | Actionable finding about a deployed encoder; demonstrated ability to build proprietary evaluation data. |
| Academic credibility | **3/10** | Workshop or benchmark track at best. Not competitive at a speaker-recognition venue with 8 speakers and private data. |
| Publication strength | **4/10** | Publishable as a preprint or technical report. Would likely be rejected at a selective venue on sample size and confounding. |

---

## 11. Verdict

# STOP MEASURING AND WRITE

More measurement cannot fix what limits this work. The two binding constraints
are **8 speakers** (the corpus holds no more with these conditions) and the
**architecture/corpus confound** (no released checkpoint crosses the families —
resolving it requires training, which is a different project). Neither is a
measurement problem.

The measurements are complete, verified clean, and the claims that survive are
stated with intervals.

**What to write:** a technical report or arXiv preprint whose abstract states
8 speakers, private corpus, and the architecture confound. Lead with A2
(CAMPPlus) and A4 (ranking does not transfer) — the two robust results. Present
A3 as an association with the confound named in the same sentence. Include all
six retractions; they are the most credible content in the document.

**Do not** submit to a selective speaker-recognition venue in this state.

---

## 12. Plain-English position

We asked which speaker encoders still recognise a person when that person
shouts, whispers, or is emotional. To ask it cleanly we used a corpus where
eight speakers say the *same 1,360 sentences* in six vocal states, so the words
never change while the voice does. Fourteen encoders scored the identical
11,935 trials, fixed before any model was loaded.

**What we found.** Error rates spread more than fivefold across encoders on the
same audio. The ranking those encoders hold on the standard public benchmark
does not carry over: the largest model in our panel placed thirteenth of
fourteen, and the model with the best published benchmark score placed eighth.
The encoder built into a widely used open-source text-to-speech system had the
highest error of all fourteen — for every speaker and every condition we
tested, without exception. When we matched model size and training recipe, the
models pre-trained on a corpus with far more speakers had lower error, though
we cannot separate that from their differing architecture.

**How strong is it.** The CAMPPlus result is solid: it survives every
disaggregation we can perform. The ranking-does-not-transfer observation is
plainly visible in the numbers. The training-data claim is an association in
observational data, confounded with architecture, and we say so. Six claims we
made during this work were withdrawn after further testing, including two of the
more attractive ones.

**What we can honestly claim.** That for these eight speakers, under these
conditions, encoder choice changes the error rate several-fold and is not
predicted by benchmark position or model size. We cannot claim this generalises
to speakers in general, that training data *causes* the advantage, or that our
error rates are comparable to public benchmark figures — our task is easier,
because enrollment and test share a recording session.

**Why anyone outside should care.** If you deploy speaker verification on people
who get emotional — call centres, voice assistants, any consumer product — the
benchmark you chose your encoder from was measured on calm read speech, and our
data suggests that ranking may not survive contact with a raised voice. And if
you build voice cloning on a speaker encoder, the identity signal your model
receives is only as good as that encoder under the conditions your users
actually produce. The tooling to check this on your own recordings is released,
dependency-free, and it will refuse to name a winner when your data cannot
support one.

**What we do not have.** Enough speakers to make a general claim, a corpus we
can share, or a controlled comparison that separates training data from
architecture. Those are the three things that would turn this from a careful
small study into a strong one.
