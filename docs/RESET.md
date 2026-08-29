# SCOPE RESET — 2026-08-29

**Owner-directed. Experiment B is stopped. No rescue experiment, no new acoustic
hypothesis, no N1/N2/N3/N4.**

This document exists because the project drifted from its question. It records
what was established, what was withdrawn, and whether the original question can
still be answered with data already on disk.

---

## THE QUESTION

> **When the same speaker changes emotional or vocal expression, does speaker
> recognition become less reliable?**

That is a *verification* question. It is answered with enrollment sets, trials
and error rates. It is **not** answered by describing what happens to a vowel.

---

## WHAT EXPERIMENT A ACTUALLY ESTABLISHED

Frozen. Survived a full integrity pass that cost it two claims. 11,935 trials,
14 encoders, 8 speakers, enrollment neutral-only and held out, verified zero
leakage.

**A answered the question above, and I did not notice.** Analysis A enrols a
speaker on neutral speech and tests them in six states. That is literally
"same speaker, changed expression, does recognition degrade."

Equal error rate, enrolled on neutral, per condition:

| encoder | Neutral | Happy | Angry | Whisper | Scared | Shouting |
|---|---|---|---|---|---|---|
| best of 14 (`redimnet_M_vb2_ptn`) | 0.000 | 0.031 | 0.027 | 0.038 | 0.050 | **0.062** |
| **the one inside a shipped TTS** (`campplus`) | 0.031 | 0.129 | 0.163 | 0.228 | 0.228 | **0.256** |

**Answer: yes, and the size of the loss is mostly a property of the encoder, not
of the speaker.** On identical audio the spread across encoders is 5-fold pooled
and 7.4-fold on whispered speech.

Established, after Holm correction over all 91 pairwise comparisons:

1. **Encoder choice changes the answer.** 28 of 91 comparisons survive
   family-wise correction.
2. **CAMPPlus has the highest error of the fourteen** — 13/13 comparisons
   survive correction, highest for **every speaker and every condition without
   exception**. Its impostor scores are far too high (0.28–0.34 where others are
   ~0.034): a compressed space that cannot separate people.
3. **Neither parameter count nor published VoxCeleb rank orders the panel.**
   Spearman rho(params, EER) = **+0.135**. The 20.8 M model ranks 13th of 14.
4. **Duration does not explain it.** Duration-matched and phrase-matched
   analyses agree in direction and ordering.
5. **Spectral denoising does not change the measurement** — a clean
   pre-registered negative, whisper least affected.
6. Two claims **withdrawn** by the integrity pass (the leader beating the
   15 M models; the "beats a model 2.4x its size" line).

---

## WHAT EXPERIMENT B ATTEMPTED

To describe *what changes acoustically* when a speaker changes state, and to use
that as a specification for a post-processor.

**That was already off-question.** Nothing about a spectral tilt tells you
whether a verification system still recognises the person. The verification
question needs verification measurements, and B stopped taking them.

---

## B CLAIMS NOW WITHDRAWN

| claim | why it died |
|---|---|
| "Shouting flattens the spectrum by −11.7 dB, 8/8 speakers" | Measured with `alpha_ratio`, whose **artifact budget is 12.09 dB** — the instrument can move that far from pitch alone. Confirmed on real data: on a gated descriptor the effect is +2.4 dB, 5/8 speakers, CI spanning zero. |
| "`hammarberg` −10.1 dB under shouting" | 17.33 dB artifact budget. 95% reproducible by pitch alone under a source tilt. |
| "`hnr` +4.0 under shouting, 8/8" | Empirical F0 coupling **r = 0.582** on real neutral speech. |
| "`cpp` −7.3 under whisper" | 9.35 dB artifact budget, and whisper has no measurable F0, so the harmonic grid it uses is spurious. |
| "Fear raises `h1_h2`, and it survives the artifact" | `h1_h2` couples with F0 at r = 0.269 — worse than the measure it was supposed to beat. |
| **All TTS transfer ratios** | One usable speaker, 12 sentences, one reference clip, no generation-variance control, wrong engine (Chatterbox, not Fish), and built on descriptors now withdrawn. |
| **Fear has more tremor than anger** | Tested and **false**. Fear has −0.50 st **less** pitch tremor and −1.40 dB **less** amplitude tremor than anger, 6/7 speakers. |
| "× null band" as an effect size | The null band is the standard error of a mean over ~680 phrases; it shrinks as 1/√n. Every such figure describes sample size, not magnitude. |
| "Specification" / "missing mechanism" language | Nothing tested whether moving any of these changes what a listener hears, or whether identity survives. |

---

## WHAT REMAINS USABLE FROM B

Only three things, and none is a finding about voices:

1. **`gate_f0.py` — the descriptor admissibility gate.** Sweep F0 with the
   spectral envelope held fixed; any descriptor that moves is measuring harmonic
   spacing. It rejected the two broken measures **and my first two attempted
   replacements**. This is a reusable method and it belongs in `spkproof`.
2. **A verified F0-estimator fix.** Integer autocorrelation lag quantises F0 at
   ~0.1 semitone and the step changes with pitch; parabolic interpolation fixes
   it. Plus an octave-jump guard that **discards** unusable runs rather than
   measuring them.
3. **`atlas_features.csv`** — 63,244 clips × 24 descriptors, extracted and
   cached. Costs nothing to keep. It is not evidence for anything.

---

## WHY B MUST NOT BE RESCUED

Two reasons, both structural, neither fixable by a better descriptor:

1. **Pitch and vocal effort have ZERO overlap in this corpus.** Neutral and
   shouted F0 distributions do not touch for any of the 8 speakers. Any
   "effort" effect is inseparable from a pitch effect **by construction of the
   recording**. No metric fixes that.
2. **The corpus fails its own difficulty control.** Fear and anger — the pair the
   literature cannot separate — are separated here by plain pitch range,
   8/8 speakers, p = 0.0001, surviving duration matching. These are *acted*
   emotions with a director. They are cleanly separated in a way spontaneous
   speech is not, so results here do not speak to the hard case.

A third descriptor would inherit both problems. **Stop.**

---

## MAPPING THE QUESTION ONTO SPKPROOF

`spkproof` 0.2.0 has three check families, all dependency-free, all reading a
table the study already has:

| module | what it answers | fits the question? |
|---|---|---|
| `check_f0` | is this MEASUREMENT contaminated? | tangential |
| `check_design` | is this COMPARISON decided by its own structure? duration confounds, impostor-pool drift, enrollment leakage, ratio drift | **yes — it validates the design** |
| `score_panel` / `rank_and_warn` / `worst_condition` | which encoder can I trust, for MY speakers and MY conditions, with speaker-bootstrap intervals and a refusal to name a winner when intervals overlap | **yes — this IS the question** |

`worst_condition(results, encoder)` is literally "where does this encoder fail
your speakers." The library already models the right thing. What it lacks is
covered in the last section.

---

## WHAT THE EXISTING DATA CAN ANSWER

`emb_cache/` holds **20,196 embeddings × 192 dims × 14 encoders**, with path
maps. Any enrollment set can be rebuilt **with no GPU and no new audio.**

**The strongest available experiment is the owner's own, recorded in project
memory before this thread began: does enrolling on expressive material instead
of neutral-only recover the loss?**

    enroll(neutral only)          -> test all six states   [ALREADY MEASURED]
    enroll(all six states, mixed) -> test all six states   [NOT YET MEASURED]
    enroll(single expressive)     -> test all six states   [NOT YET MEASURED]

This is answerable now because it is centroid arithmetic over cached vectors.

Why it is the right next step:
- It is the **deployment** question. "Enrol your users on calm read speech and
  they fail when they get angry" is a finding; "enrol them on 90 seconds that
  includes one raised-voice sample and you recover X of the loss" is an
  **instruction**.
- It uses the frozen trial list unchanged, so it inherits A's verified zero
  leakage, fixed impostor pool and duration matching.
- It is measured across 14 encoders, so the answer can be reported as a property
  of the problem rather than of one model.

⚠️ **The known trap, recorded in project memory:** an earlier attempt at this
compared two enrollment sets that differed by **5 vs 8 minutes of audio**, and
duration alone moved embeddings 0.15–0.38 cosine. **Equalise MINUTES, not clip
counts.** Any version of this that matches clip counts is confounded before it
starts and must not be run.

---

## WHAT THE EXISTING DATA CANNOT ANSWER

Stated plainly, not worked around:

1. **Whether any of it generalises.** 8 speakers, one studio, one recording
   chain, one session, one director. This is a claim about eight people.
2. **Absolute error rates.** Enrollment and test share a session, so channel and
   vocal state are shared and the task is easier than deployment. The near-zero
   neutral EERs show it. **These numbers must never be quoted against VoxCeleb
   figures.**
3. **Anything causal.** Encoder differences are observational, over third-party
   checkpoints with unknown recipes, and architecture is fully confounded with
   training corpus — no released checkpoint crosses the two families.
4. **Spontaneous emotion.** Everything here is acted, and the difficulty control
   above shows that matters.
5. **Whether a post-processor could help.** Nothing measured connects an acoustic
   change to a perceptual or detector outcome. That needs a listening panel.
6. **Whether Fish or any deployed TTS preserves identity.** Never measured. The
   Chatterbox arm is withdrawn.

---

## NEXT EXPERIMENT, IF ANY

**One, and only after the owner says so.**

> **Enrollment composition versus expressive robustness.** Rebuild speaker
> centroids from cached embeddings under enrollment sets that are matched on
> total MINUTES and differ only in emotional composition. Re-score the frozen
> trial list. Report per encoder, per condition, per speaker, with the
> speaker-level bootstrap and Holm correction already used in A.

- **Cost:** CPU only, no GPU, no new recording, no training. Hours.
- **Pre-registration required before running**, in the frozen style of
  `PROTOCOL_A.md`, including the duration-equalisation rule and a falsification
  clause.
- **Falsifier to write in advance:** if expressive enrollment does not reduce
  expressive EER at matched minutes, that is a clean negative and gets reported
  as one.

**Not next:** any acoustic descriptor, any TTS measurement, any training, any
listening test, and any attempt to revive B.

---

## WHAT SHOULD GO INTO `spkproof`

So another researcher can run this robustness test without rebuilding it:

1. **`enrollment_sweep()`** — the missing primitive. Given embeddings, labels and
   condition tags, build centroids under different enrollment compositions
   **matched on duration**, score a trial list, and return EER per condition per
   composition. This is the experiment above, generalised. It does not exist in
   any library I am aware of.
2. **Fix the paired/marginal inconsistency.** `compare-encoders` uses the
   conservative MARGINAL overlap test while this project's own analysis uses the
   PAIRED bootstrap on differences. The library is currently weaker than the
   method it documents.
3. **Add the correct resampling unit.** The integrity pass showed each speaker
   serves as impostor under every other, so the independent unit is the SPEAKER
   on both sides — a vertex bootstrap over the trial graph. The current bootstrap
   resamples enrollment identities only, which produced intervals up to 58% too
   narrow.
4. **Add multiplicity control.** Declared families plus Holm. Uncorrected, this
   project would have called 59 of 91 comparisons established; 28 survive.
5. **Port `gate_f0`** as `check_descriptor` — the one genuinely reusable thing B
   produced. Any study comparing a spectral statistic across conditions that
   differ in pitch needs it, and the failure it prevents is invisible without it.
6. **Do not ship** anything else from B. There is no validated acoustic finding
   to package.
