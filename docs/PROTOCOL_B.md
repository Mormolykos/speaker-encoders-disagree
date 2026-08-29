# PROTOCOL — Experiment B: the vocal-state atlas

**FROZEN 2026-08-29, before any feature was extracted.**
Amendments append below the line with a date. Nothing above it is edited.

---

## 1. Research question

**Holding the words constant, what does a human voice actually change when it
changes state — and by how much?**

Not "can a model classify emotion." The deliverable is a **specification**: for
each vocal state, the direction and magnitude of movement in a set of
level-independent acoustic descriptors, measured within speaker and within
phrase. That specification is what a post-processor has to reproduce, and what
any TTS system can be scored against.

## 2. Why this cannot already exist

Published emotional-speech corpora carry different emotions on **different
sentences**. Any neutral-to-angry difference measured there is confounded with a
lexical one, and the confound cannot be removed after the fact.

This corpus has the property that removes it: **the same 1,360-sentence script,
every speaker, every state.** So for a given speaker and a given phrase, the
neutral clip and the shouted clip differ in *exactly one thing* — the state. The
delta is a paired within-speaker, within-content measurement, and that is a
design published corpora cannot offer.

Scale available: 8 speakers × 5 non-neutral states × up to 1,360 shared phrases.

## 3. Hypotheses

- **HB1** The neutral→state delta has a **consistent direction across speakers**
  for at least one descriptor per state. (If every speaker moves a descriptor the
  same way, that descriptor is part of the state's specification.)
- **HB2** States are **separable** by their delta vectors — the delta for
  shouting is distinguishable from the delta for angry, which are the two most
  often conflated.
- **HB3** Shouting's delta is dominated by **spectral-balance and phonation**
  descriptors (alpha ratio, Hammarberg index, CPP, H1–H2), **not by F0 alone**.
  A system that raises pitch and gain is not shouting.
- **HB4** Whisper's delta is dominated by **loss of periodicity** (voiced
  fraction, HNR, CPP), and is the state furthest from neutral in descriptor
  space.

## 4. What would falsify this experiment — decided in advance

- **If within-speaker variation across NEUTRAL repeats is as large as the
  neutral→state delta**, the descriptor set cannot see state at this resolution
  and B fails. This is the primary falsifier, it is computed first, and it is
  reported whichever way it comes out.
- If no descriptor moves in a consistent direction across all 8 speakers for any
  state, **HB1 fails** and there is no shared specification to write. That is a
  publishable negative and must be reported as one.
- If the delta direction reverses when the analysis is restricted to a
  duration-matched subset, duration is driving it and **no claim about phonation
  may be made** from the unrestricted analysis.

## 5. Design

**B1 — paired delta atlas (primary).**

    for each speaker S, state C, phrase P present in BOTH (S, Neutral, P)
                                                     and (S, C, P):
        delta(S, C, P) = descriptors(S, C, P) - descriptors(S, Neutral, P)

Same speaker. Same words. Same recording session. Same microphone. The only
thing that differs is the state. Reported per speaker, never pooled without the
per-speaker table beside it.

**B0 — the null band (computed FIRST, before any delta is looked at).**
Within (S, Neutral), split the phrases into two random halves and compute the
same delta between halves. This is the movement the corpus shows when
**nothing changes**. Every B1 effect is reported against this band. A delta
smaller than the null band is not a finding, whatever its p-value.

**B2 — the synthetic gap (secondary, and weak; labelled as such everywhere).**
The corpus holds **two** synthetic voices, both confirmed by the owner:
I09 (OpenAI TTS) and **I02** (confirmed 2026-08-29). Measured:
I09 is **neutral-only in all 13 languages** (Angry/Happy/Scared/Shouting/
Whisper folders exist and are empty), and has **no English and no Greek**.

**Therefore no synthetic voice in this corpus performs the six states, and B2
cannot compare state deltas between human and synthetic.** B2 is restricted to
what the data actually supports: **within-state dispersion at neutral** — how
much a synthetic voice varies across takes versus a human, phrase-matched, in
the 9 languages Pan and I09 share (Pan holds 10 clips per state per
language there). One human, two synthetic voices. It is an anchor, not a result,
and no headline may rest on it.

**B3 — the TTS gap (NOT in this protocol).** Requires generating state-labelled
speech from the same script and measuring its deltas against the B1
specification. That is a separate protocol and a separate GPU cost, and it is
where the product question is actually answered.

## 6. Descriptors — all level-independent, and that is not optional

Retraction 1 of this project was caused by measuring loudness after
peak-normalising, so the statistic was crest factor. **No descriptor here is an
amplitude.** Clips are RMS-normalised before analysis, which is safe *only*
because every descriptor below is invariant to a gain change by construction.
That invariance is asserted here and **verified in code** by a scale-invariance
test at import: every descriptor must return the same value on a clip and on the
same clip multiplied by 0.3.

Based on the eGeMAPS minimal set (Eyben et al., 2016), which is a standard and
citable choice rather than a set invented for this study.

| descriptor | what it captures | gain-invariant because |
|---|---|---|
| `f0_med` | pitch level (semitones) | frequency |
| `f0_iqr` | intonation range (semitones) | frequency |
| `f0_slope` | declination over the clip | frequency |
| `f0_perturb` | frame-to-frame F0 instability (**a jitter proxy, not Praat jitter**) | frequency difference |
| `amp_perturb` | frame-to-frame log-energy instability (**a shimmer proxy**) | difference of logs |
| `hnr` | harmonics-to-noise (dB) | ratio |
| `cpp` | cepstral peak prominence — periodicity/dysphonia | prominence over a regression line |
| `h1_h2` | open quotient / phonation mode (dB) | difference |
| `alpha_ratio` | spectral balance, 50–1000 vs 1000–5000 Hz (dB) | difference |
| `hammarberg` | max(0–2 kHz) − max(2–5 kHz) (dB) | difference |
| `slope_0_500`, `slope_500_1500` | spectral tilt in two bands | log-spectrum regression |
| `voiced_frac` | proportion voiced | relative voicing threshold |
| `voiced_run_med` | median voiced-run length (s) | relative voicing threshold |
| `artic_rate` | voiced onsets per second | relative voicing threshold |
| `dur_sec` | **covariate only, never a finding** | — |

## 7. Duration — a first-class variable again

Measured on this corpus: for the SAME phrase, shouting runs **+0.80 s** longer
than neutral (angry +0.08, happy +0.16, scared +0.38, whisper +0.41).
`voiced_run_med` and `artic_rate` depend on clip length by construction.

Therefore: `dur_sec` is carried as a covariate on every delta, **and** HB1/HB3
are re-tested on a subset restricted to phrase pairs whose duration ratio is
within ±15%. If the direction reverses on that subset, §4 fires.

## 8. Statistics

**The unit is the speaker.** Phrases within a speaker are not independent.
Per-descriptor, per-state: report the per-speaker mean delta (8 numbers), then a
bootstrap CI over **speakers**, B = 20,000, seed 20260829.

Sign consistency across the 8 speakers is tested with an **exact sign test**
(8/8 in one direction is p = 0.0078 two-sided), which needs no distributional
assumption and is the honest test for "does every speaker do this."

**Multiplicity:** the confirmatory family is descriptors × states =
16 × 5 = **80** comparisons. Holm–Bonferroni within that family at family-wise
α = 0.05, declared here, before extraction.

Language: **established** only where the corrected interval excludes zero AND
the effect exceeds the B0 null band. **suggestive** otherwise. Never "proves",
"causes", or "best".

## 9. Confounds named before running

1. **Level** — killed by construction (§6) and verified by a scale-invariance
   test in code.
2. **Content** — killed by design; the same phrase is on both sides.
3. **Duration** — not killed. Covariate plus a matched-subset re-test (§7).
4. **Same session** — neutral and state come from one session, so channel and
   room are shared. This *helps* the paired design and means the deltas are not
   contaminated by channel; it also means nothing here generalises across
   recording setups.
5. **Acted, not elicited.** Every state is performed. Acted shouting may differ
   acoustically from spontaneous shouting. This bounds every claim and belongs
   in the abstract.
6. **Eight speakers.** Same bound as Experiment A. A shared direction across 8
   people is not a claim about humans.
7. **F0 estimation errors** rise under whisper and shouting — exactly the states
   of interest. Frames below a voicing-confidence floor are dropped, the dropped
   fraction is **reported per state**, and any F0 descriptor computed from fewer
   than 10 voiced frames is recorded as missing, never imputed.

## 10. Cost, declared in advance

CPU only. No GPU. No model. No training. No generation. Nothing is downloaded.

**Staged, and this is a process rule now:** a timing probe on 20 clips first,
then a 150-phrase-per-cell run (~7,200 clips), and only then the full pass.
**Partial results are written to disk continuously**, so the run can be read
before it finishes and killed without losing work. No job in this project runs
longer than 30 minutes without producing a number that can be inspected.

## 11. Reproducibility

Seed 20260829. Python 3.11, numpy 1.26.4, scipy 1.17.1, librosa 0.11.0,
soundfile 0.14.0. Source: `<CORPUS>\Dataset A1` and `A2`, read-only.

---

## AMENDMENTS

### 2026-08-29 — from the 30-clip timing probe, before any atlas number existed

Three things were found by probing one speaker (Chrisa, Neutral/Shouting/Whisper)
and are recorded here because they change the method, not the result.

**A1. The voicing threshold is a declared parameter and the sweep is mandatory.**
At r ≥ 0.45 whispered speech scored `voiced_frac` = 0.43, which is spurious
periodicity — a whisper has no voicing to find. The probe was therefore repeated
at r ∈ {0.45, 0.60, 0.75}:

| descriptor | Neutral | Shouting | Whisper | stable across threshold? |
|---|---|---|---|---|
| `cpp` | 18.9 → 19.4 | 19.8 → 20.1 | 14.1 → 14.0 | **yes** |
| `h1_h2` | 10.7 → 10.6 | 4.1 → 4.0 | 3.2 → 4.5 | **yes** |
| `alpha_ratio` | 17.8 → 18.2 | 10.5 → 9.9 | 10.2 → 12.0 | **yes** |
| `voiced_frac` | 0.66 → 0.59 | 0.76 → 0.68 | 0.43 → 0.22 | **no** |
| `artic_rate` | 3.1 → 2.7 | 1.9 → 3.0 | 7.6 → 4.1 | **no** |
| `f0_med` (whisper) | — | — | 27.3 → 27.9 st | spurious at every value |

**Consequences, fixed now rather than after seeing the atlas:**
- r = 0.60 is the primary. Any conclusion that changes across the three values
  is not a conclusion and must be reported as threshold-dependent.
- **F0 descriptors are not interpretable for WHISPER at any threshold** — the
  estimate pins near the top of the search range. Whisper's row for `f0_med`,
  `f0_iqr`, `f0_slope` and `f0_perturb` is reported as **not measurable**, never
  as a value. Whisper's finding must rest on `cpp`, `hnr`, `h1_h2` and
  `voiced_frac`, which is what §3 HB4 already predicted.
- `voiced_frac` and `artic_rate` are threshold-sensitive and carry a standing
  caveat wherever they appear.

**A2. A real bug, found because the number was physically wrong.** `cpp` was
computed by regressing the raw cepstrum and returned 0.1–0.3. Cepstral peak
prominence is defined on the log magnitude in dB and occupies roughly 5–15 dB.
Fixed; it now returns 14–20. No test caught this — the value being impossible
did.

**A3. Anti-aliasing.** Resampling 48 kHz → 16 kHz by linear interpolation aliases
content above 8 kHz down into 1–5 kHz, which is exactly where `alpha_ratio` and
`hammarberg` are measured. Replaced with a polyphase anti-aliased resample.
This was 85% of the runtime as well: 46 ms/clip → 12 ms/clip.

**A4. Family size correction.** §8 declared 16 × 5 = 80 comparisons. `dur_sec`
is a covariate and carries no claim (§6), so the confirmatory family is
**15 × 5 = 75**. Holm is applied over 75.

---

### 2026-08-29 (later) — B3 IS POSSIBLE WITHOUT GENERATING ANYTHING

§5 said B3 "requires generating state-labelled speech" and was out of scope.
**That was wrong: the generated speech already exists.** `greek_tts/out/` holds
**144 clips** produced 2026-08-28 by Chatterbox Multilingual (chatterbox-tts
0.1.7), 12 held-out Greek probe sentences × 2 speakers × 3 states × 2 reference
languages, with `manifest.json` recording the model, parameters, and the SHA of
every reference clip.

The filename encodes the reference that was used —
`GR-PROBE-07__giouli_shouting.wav` was conditioned on **Giouli's real Greek
shouting**. So the model was handed a shouting human and asked to speak. This is
the product question in its exact form:

> **When a real larynx shouts and a synthesiser is asked to copy it, which
> acoustic properties actually transfer, and which are simply not reproduced?**

**B3 is therefore added, pre-registered here before any TTS descriptor was
computed.** Giouli and Pan also recorded the full 1,360-phrase script in Greek in
all six states, so the human Greek delta is estimated at full power and the TTS
delta is measured against it.

**HB5.** The TTS neutral→shouting delta is **smaller in magnitude** than the
human neutral→shouting delta on the vocal-effort descriptors (`alpha_ratio`,
`hammarberg`, `h1_h2`). The per-descriptor shortfall is the specification a
post-processor has to close.

**What would falsify HB5:** if the TTS delta matches or exceeds the human delta
on those descriptors, then this system already transfers phonation and there is
no gap to close on that dimension. That is a real possible outcome and it must
be reported as one.

**Confounds, named before looking:**
1. **12 sentences per cell against 1,360.** The TTS side is small. No interval
   is claimed on it beyond what 12 sentences support, and the sign test used for
   B1 does not apply — there are 2 speakers, not 8.
2. **The probe sentences are held out and were never recorded by a human**, so
   the human and TTS sides do not share text. Only the *within-system delta* is
   compared, never an absolute value, because the delta cancels most of the
   content baseline. This is stated as a limitation, not as a solution.
3. ⚠️ **The TTS output never passed through a microphone or a room.** `hnr` and
   `cpp` will therefore be biased upward for the synthetic arm for reasons that
   have nothing to do with phonation. **Those two descriptors are excluded from
   the B3 headline** and reported only as a caution.
4. TTS output is 24 kHz, human audio 48 kHz. Both are resampled to 16 kHz by the
   identical anti-aliased path, so the analysis band is shared, but the synthetic
   arm has no content above 12 kHz to begin with. The descriptors used all sit
   below 5 kHz.
5. Conditioning used a **single reference clip**, not a speaker centroid.
6. This is **one TTS system at one parameter setting** (exaggeration 0.5,
   cfg_weight 0.5). Nothing here generalises to other systems or settings.

---

### 2026-08-29 (third) — THE PRE-REGISTERED PRIMARY TEST HAS ZERO POWER. REPLACED.

**Found by running the analysis on a 3-speaker partial extraction, before any
8-speaker number existed. This is a mathematical defect in §8, not a reaction to
a result.**

§8 declared the **exact sign test** across the 8 speakers as the headline test,
and Holm over a **75-comparison** family. Those two cannot coexist:

- with n = 8, the smallest attainable two-sided sign-test p is 2 × 2⁻⁸ = **0.0078**
  (all eight speakers moving the same way — the strongest possible evidence)
- Holm over 75 comparisons requires the smallest p ≤ 0.05 / 75 = **0.00067**

**0.0078 > 0.00067, so no row could ever be declared, however large the effect.**
The gate was unfirable. Any *exact* test on 8 exchangeable units hits the same
wall — a sign-flip permutation test also floors at 2/256 — so this is not fixed
by swapping in a different exact test, and it must not be fixed by shrinking the
family until the arithmetic passes, which would be choosing the correction to
suit the test.

**The real problem is that the sign test is the wrong primary here.** It reduces
each speaker to a ±, discarding that the speaker's mean delta is itself estimated
from ~1,360 phrase pairs and that the observed effects run an order of magnitude
above the B0 null band. That information is the whole point of the parallel
corpus.

**Replacement, effective now:**

- **PRIMARY:** bootstrap p-value on the per-speaker mean delta, resampling the 8
  speakers, B = 20,000, Holm over the 75-comparison family. This is the same
  method Experiment A settled on, so the two experiments now use one procedure.
  Its p-floor is 1×10⁻⁴, below Holm's strictest threshold here.
- **REPORTED ALONGSIDE, descriptive:** the sign count (how many of 8 speakers
  move the same way). 8/8 is stated as a consistency fact, never as the gate.
- **UNCHANGED:** a row is still only a finding if it also exceeds the **B0 null
  band** and does not reverse direction on the **duration-matched subset**.
- **ADDED:** `|effect| / null_band` is reported as the effect size. It needs no
  multiplicity correction because it is descriptive, and it is the number that
  actually says whether a state moves a descriptor further than the corpus moves
  on its own.

**Declared before the fact:** the bootstrap over 8 units is an approximation and
is less conservative than an exact test. Where a row's verdict depends on the
difference between the two, that will be stated explicitly in the results.
