# PROTOCOL — Experiment D: does expressive enrollment recover the expressive loss?

**FROZEN 2026-08-29, before any embedding was read and before any score,
centroid or error rate was computed for any arm.**

Owner-directed. This is the experiment recorded in project memory before this
thread began, and the one `RESET.md` §"NEXT EXPERIMENT, IF ANY" names as the
only permitted next step.

**Amendments append below the amendment line, with a date. Nothing above it is
edited, and no number in it is edited after a result is seen.**

Scope, fixed by the owner and not negotiable inside this document: **CPU only.
No GPU. No new audio. No training. Experiment B is not revived. No acoustic
descriptor is computed or proposed.**

---

## 1. Question

> **A speaker enrolled on neutral read speech is recognised less reliably when
> they get angry, frightened, or raise their voice. Experiment A measured that
> loss. Does enrolling the same speaker on expressive material instead —
> at the same number of seconds of audio — recover it?**

Experiment A answered *"does recognition degrade under expression"*: yes, and
the size is mostly a property of the encoder. That is a **finding**.

This experiment asks whether the loss is **an instruction**: *enrol your users
on 40 seconds that includes raised voice and you recover X of it.* A finding
tells a reader what is true. An instruction tells them what to do. Only the
second one changes anybody's deployment.

## 2. Why this is answerable now, and cheaply

`emb_cache/` holds **20,196 embeddings × 192 dims × 14 encoders**, each with a
path map (`*.paths.json`) and a success mask (`*.ok.json`). A speaker centroid
is the mean of the rows named by an enrollment list, L2-normalised. A trial
score is a dot product. **Every arm in this protocol is arithmetic over vectors
that already exist on disk.** No model is loaded, no audio is read for content,
no GPU is touched.

The only audio access in this experiment is a **44-byte WAV header read** to
recover clip duration (`build_trials.py: wav_seconds`), which is the same
metadata the frozen manifest was built from.

## 3. What is inherited, and what is NOT

**Inherited from Experiment A, unchanged:**

| property | source | why it matters here |
|---|---|---|
| the 8 target speakers | `PROTOCOL_A.md` §4 | same population, so D's numbers sit beside A's |
| the fixed impostor set = the 8 targets | `build_trials.py` F1b | impostor population identical in every condition and every arm |
| the duration band **1.8–3.2 s** | `build_trials.py --band` | every clip used anywhere in D is in-band |
| the 8 files that failed to embed | `emb_cache/*.ok.json` | listed in §4, excluded everywhere, in every encoder |
| the vertex bootstrap over speakers | `integrity_pass.py: eer_w` | the resampling unit that cost Experiment A two claims |
| Holm correction inside declared families | `integrity_pass.py: holm` | 28 of 91 survived in A; the same discipline applies here |
| the vocabulary rule | `DECISIONS.md` 2026-08-28 (late) | "established" only where a corrected interval excludes zero |

**NOT inherited — stated plainly because a reader will otherwise assume it:**

⚠️ **D does not use the frozen 11,935-trial list whole. It uses a declared
SUBSET of it, and it uses a DIFFERENT, smaller enrollment set.** Both are forced
by the design and both are specified in §6 and §7.

⚠️ **Consequently, no EER in `RESULTS_D.md` may be compared with any EER in
`RESULTS_A.md`, `RESULTS_FINAL.md`, `INTEGRITY_PASS.md` or `PAPER_DRAFT.md`.**
D enrols on ~38 s where A enrolled on ~85 s, and D scores 16 genuine clips per
expressive cell where A scored 40. **The neutral-only arm inside D is the only
legitimate baseline for D**, and it is re-measured here rather than quoted.
`trials.jsonl`, `enrollment.json` and `scores.csv` are **read-only** in this
experiment and are not rewritten.

## 4. Corpus, units, exclusions

**Speakers (8, all targets, all six states):** Chrisa, Elena, Gianna, Giouli,
Synovia, Fotis, Pan (A1) · Irini (A2). English only. Greek (analysis G) is out
of scope for D.

**States (6):** Neutral, Angry, Happy, Scared, Shouting, Whisper.

**Encoders (14), taken from `emb_cache/*.npy`, not from `encoders.py`** — the
cache is the authority and `encoders.py` cannot be imported without torch, which
this experiment must not need: `campplus`, `ecapa`, `redimnet2_b6`,
`redimnet_M_vb2`, `redimnet_M_vb2_ptn`, `redimnet_S_vb2`, `redimnet_S_vb2_ptn`,
`redimnet_b2`, `redimnet_b3`, `redimnet_b3_ptn`, `redimnet_b5`,
`redimnet_b5_ptn`, `redimnet_b6`, `redimnet_b6_lm`.

**EXCLUDED everywhere, in every encoder, in every arm — the 8 clips that failed
to embed.** All are sub-word fragments and none is in-band, so none can enter a
pool, but they are named so the exclusion is verifiable rather than assumed:

```
A1\Female\Chrisa\English\Scared\0945.wav
A1\Female\Giouli\English\Whisper\1089.wav
A1\Female\Synovia\English\Angry\0615.wav
A1\Female\Synovia\English\Scared\0610.wav
A1\Male\Fotis\English\Whisper\0615.wav
A2\Female\Irini\English\Angry\0017.wav
A2\Female\Irini\English\Whisper\0602.wav
A2\Female\I03\English\Whisper\0617.wav
```

**Seeds, frozen:** selection `SEED = 20260829`; bootstrap `BOOT_SEED = 20260830`.

## 5. Hypotheses and the pre-registered prediction

- **H1 — mixed enrollment.** At matched minutes and matched clip counts,
  enrolling on all six states reduces pooled expressive EER relative to
  enrolling on neutral only.
- **H2 — matched-state enrollment.** Enrolling on state *s* reduces EER when
  testing state *s*, relative to neutral-only enrollment. Expected to be the
  largest effect if any effect exists.
- **H3 — the cost side.** Mixed enrollment changes EER on held-out **neutral**
  speech. Two-sided: a composition change that helps expression but wrecks
  neutral is not a deployment instruction, it is a trade, and the trade has to
  be priced.
- **E1 (exploratory) — transfer.** Does enrolling on state *s* help condition
  *c ≠ s*? Reported as a 5×5 matrix per encoder. No confirmatory claim.
- **E2 (exploratory) — per speaker.** Every effect is reported per speaker.
  Never average a speaker away (`DECISIONS.md`, design constraint 4).

**Pre-registered prediction, written before the run so it can be wrong:**
H2 > H1 > 0 in effect size; the largest absolute gains fall to `campplus`,
which has the most loss available to recover (pooled EER 0.201 in A); the
smallest to `redimnet_M_vb2_ptn` (0.042), which has little room. **Stated risk
that would produce a null:** enrolling on expressive material moves the
*impostor* scores as well as the genuine ones — a broader centroid can be closer
to everybody — so genuine gains may cancel against impostor gains and leave EER
flat. That mechanism is the reason this is worth running rather than assuming.

## 6. ⚠️ THE TRAP, AND THE RULE THAT DISARMS IT

**The recorded failure:** an earlier attempt at this comparison used two
enrollment sets differing by **5 vs 8 minutes** of audio, and duration alone
moved embeddings **0.15–0.38 cosine**. Anything that matches **clip counts**
instead of **minutes** is confounded before it starts and must not be run.

**Rule D-DUR, frozen. Every enrollment set in every arm satisfies all four:**

1. **In-band.** Every enrollment clip has duration in **[1.8, 3.2] s** — the
   same band the frozen trial list uses.
2. **Count-matched.** Every arm uses exactly **N = 18** clips per speaker.
3. **Minutes-matched.** Every arm's total enrollment duration for a speaker
   falls within **± 0.5 s** of that speaker's target `M_s`, where `M_s` is the
   midpoint of the window of totals achievable by **all seven arms** for that
   speaker. Measured before freezing, from WAV headers only:

   | speaker | achievable window (s) | `M_s` (s) | window width |
   |---|---|---|---|
   | Chrisa | 34.4 – 38.1 | **36.3** | 3.7 |
   | Elena | 35.0 – 43.1 | **39.0** | 8.0 |
   | Fotis | 34.1 – 41.6 | **37.8** | 7.5 |
   | Gianna | 35.2 – 43.4 | **39.3** | 8.3 |
   | Giouli | 35.5 – 43.3 | **39.4** | 7.8 |
   | Irini | 34.4 – 39.6 | **37.0** | 5.2 |
   | Pan | 39.3 – 43.5 | **41.4** | 4.2 |
   | Synovia | 34.7 – 39.7 | **37.2** | 5.0 |

   All eight windows are non-empty, so no speaker is dropped for infeasibility.
   ±0.5 s lies inside the narrowest window (Chrisa, 3.7 s).
4. **Shape-checked.** Because N and the total are both fixed, the mean clip
   duration is equal across arms **by construction**. What is left is
   distribution *shape*, so the two-sample KS statistic between each arm's
   enrollment durations and the neutral-only arm's is computed and reported per
   speaker. **Declared criterion: KS > 0.34** (the 95% critical value for
   n=m=18) **is reported as an inadequate match for that speaker-arm, in the
   results table, whether or not it helps the conclusion.**

**Why both count and minutes are fixed, when the recorded trap names only
minutes.** A centroid is a mean of N vectors: at equal total seconds, 12 long
clips and 24 short ones do not average the same amount of noise. Matching
minutes alone would trade a duration confound for a *count* confound. Fixing
both removes the choice, and the narrow band makes it feasible. This is stricter
than the rule the owner recorded, and it is stricter in the direction that
cannot flatter the result.

**Honest limit of D-DUR, declared now rather than discovered later.** The
in-band restriction means the enrollment sets available here span only ~10% in
total duration, so this protocol **cannot** decompose "minutes" from "clip
count" experimentally — the corpus does not contain in-band neutral clips long
enough. That decomposition is *not attempted*, and no sentence in `RESULTS_D.md`
may imply it was. What replaces it is the dose curve of §8, V3, which measures
how much EER moves per second of enrollment audio and therefore how much a
residual ±0.5 s mismatch could possibly matter.

## 7. Arms, donor pools, and the trial subset

### 7.1 The seven arms

| arm | enrollment composition | N |
|---|---|---|
| `neutral` | 18 Neutral | 18 |
| `mixed6` | 3 each of Neutral, Angry, Happy, Scared, Shouting, Whisper | 18 |
| `only_Angry` | 18 Angry | 18 |
| `only_Happy` | 18 Happy | 18 |
| `only_Scared` | 18 Scared | 18 |
| `only_Shouting` | 18 Shouting | 18 |
| `only_Whisper` | 18 Whisper | 18 |

**`neutral` is the baseline and it is re-measured here, not quoted from A.**

**Nesting rule.** `mixed6`'s 3 clips for state *s* are a **subset** of the 18
clips chosen for `only_s` (and for Neutral, a subset of the 18 chosen for
`neutral`). This keeps the set of clips withdrawn from testing to exactly 18 per
speaker-state, and it makes the arms maximally comparable: they differ in
composition and in nothing else that could be avoided.

### 7.2 Where enrollment audio comes from, and why the trial list must shrink

Only clips that already have a cached embedding can be used, and in `emb_cache`
every expressive clip of a target speaker is a **test clip in the frozen list**.
Putting one into that speaker's own enrollment set without removing it from
testing is enrollment leakage — the exact defect `check_design` exists to catch.

Therefore:

- **Neutral donors** = the frozen `enrollment.json` list for that speaker (40
  in-band clips, ~84 s, already held out from all testing in A). **Costs no
  trials.**
- **Expressive donors** for cell (speaker, state) = the in-band genuine clips of
  that cell in the frozen list, analysis **A ∪ B**, de-duplicated. Pool sizes
  measured before freezing: 40–72 per cell, minimum 40.
- **Every clip drawn as a donor is removed from the genuine test set of EVERY
  arm**, so all seven arms are scored on **identical trials** and the comparison
  is paired.

### 7.3 The D trial subset — declared exactly

- **Genuine, expressive:** for each speaker and each of the 5 expressive states,
  **16 clips**, drawn from that cell's **analysis-A** genuine clips minus the 18
  donors. Because analysis A contributes exactly 40 clips to every cell, at
  least 22 remain in every cell, so 16 is always attainable with selection
  freedom. → 5 × 8 × 16 = **640 trials**.
- **Genuine, neutral:** **36 clips** per speaker from the `NeutralHeldout` cell
  (capped at 36 because Irini has 36; equal weight per speaker). → **288**.
- **Impostor:** **all analysis-A impostor trials, unchanged**, for all six
  conditions — 448 per condition. An impostor clip belongs to a different
  speaker than the enrolled one, so it can never leak into the enrolled
  speaker's centroid, and keeping the impostor side whole preserves A's fixed
  impostor population. → 6 × 448 = **2,688**.

**Total: 3,616 trials per arm, scored under 7 arms × 14 encoders.**

**Why 16 and not "everything that is left".** Leftovers run 22–48 clips
depending on how many analysis-B clips a cell contributed. An unequal genuine
count across conditions would silently weight the pooled expressive EER toward
whichever condition happened to have more spare clips. Fixing 16 everywhere
restores the balanced structure Experiment A had.

**Test-side duration balancing.** Drawing 18 donors under a total-duration
constraint can bias what is left behind — that would be a confound created by
this protocol's own selection step, and it is the first thing a skeptical
reviewer would name. So the 16 test clips per cell are chosen from the ≥22
remaining so that, **within a speaker, the mean test-clip duration is equal
across the five expressive conditions to within ± 0.10 s** where attainable.
The realised per-cell mean and the attained tolerance are reported for every
cell. Where ±0.10 s is not attainable the cell is reported with its actual
deviation; it is never silently accepted.

### 7.4 Leakage, stated as an assertion the code must satisfy

For every arm, every speaker, every encoder:

> **no clip in that speaker's enrollment list appears as a genuine test clip for
> that speaker anywhere in the D trial subset.**

This is checked as a hard gate (§8, V4), not asserted in prose.

### 7.5 ⚠️ C1 — the confound this design cannot remove, named in advance

`ATTACK_B_VERDICT.md` records that **every shouted clip in this corpus is
normalised to exactly −3.31 dBFS while neutral clips sit at −9 to −21 dBFS.**
So `only_Shouting` enrols and tests at a matched level, and `neutral` does not.
If a speaker encoder is not perfectly gain-invariant, part of any same-state
advantage in the Shouting arm is **level matching, not phonation matching.**

Measuring clip level is an acoustic descriptor and is out of scope by owner
instruction, so **this protocol cannot test C1 directly and does not pretend
to.** Two things follow, both pre-committed:

1. **`RESULTS_D.md` must state C1 beside any Shouting result**, and must not
   offer a phonation mechanism for it.
2. **A cheap internal discriminator is pre-registered:** `mixed6` contains only
   3 shouted clips out of 18 and is therefore *not* level-matched to any single
   condition. If `mixed6` recovers a large share of what `only_Shouting`
   recovers on the Shouting condition, a pure level-matching explanation is
   weakened; if `only_Shouting` helps and `mixed6` does not, C1 becomes the
   leading explanation and is reported as such.

### 7.6 ⚠️ C2 — phrase overlap, measured because it cannot be eliminated

The corpus is parallel: the same phrases recur across states. Requiring that no
enrollment phrase appear among the test phrases is **infeasible** — measured
before freezing, the candidate pools hold only 150–297 distinct phrases per
speaker (Chrisa 150, with 45% of phrases appearing in more than one pool)
against 108 enrollment slots plus 116 test slots. A hard rule would be
unsatisfiable for at least one speaker, so it is not adopted.

Instead, pre-registered:

1. The **phrase-overlap rate** — the share of test clips whose phrase also
   appears in that arm's enrollment set — is reported **per arm**. If it differs
   between arms by more than **5 percentage points**, that is reported as a
   residual confound in the results, not buried.
2. **Declared sensitivity analysis:** the primary comparison is re-run on the
   subset of test clips whose phrase appears in **no** arm's enrollment set.
   **Pre-committed criterion: if the direction of the primary effect flips on
   that subset, the primary result is reported as content-confounded.** If the
   clean subset holds fewer than 5 clips per speaker-cell, the check is declared
   **underpowered** and reported as underpowered — not as a pass.

## 8. ⚠️ VALIDATE THE INSTRUMENT BEFORE MEASURING WITH IT

Standing rule, from `DECISIONS.md`: *"run the instrument-validity check FIRST.
It took five minutes and it would have prevented a day of work."* It has cost
this project two days across two separate failures. `validate_d.py` runs first,
writes `VALIDATION_D.md`, and **`analyze_d.py` refuses to run** unless the hard
gates below are recorded as PASS.

| # | check | what it proves | gate |
|---|---|---|---|
| **V1** | **Reproduction.** Rebuild the neutral centroid from the *exact* frozen `enrollment.json` paths and re-score the *exact* frozen trial list from `emb_cache`; compare per-encoder, per-condition EER with `scores.csv`. | that this thread's centroid-and-score code is the same instrument that produced Experiment A. If it cannot reproduce the frozen numbers, nothing downstream means anything. | **HARD.** Max abs difference in per-trial score **> 1e-6**, or any per-condition EER difference **> 1e-9**, aborts. |
| **V2** | **Estimator self-check.** Weighted EER at unit weights vs `spkproof.panel.equal_error_rate`, as `integrity_pass.py` item 0 does. | that the bootstrap's weighted estimator equals the reference estimator. | **HARD.** > 1e-9 aborts. |
| **V4** | **Leakage.** Assert §7.4 over every arm × speaker × encoder, and assert that no excluded (§4) path enters any pool. | zero enrollment leakage, which is the whole reason the trial list had to shrink. | **HARD.** Any violation aborts. |
| **V5** | **Cache integrity.** Every path used by D is present in all 14 `*.paths.json` at the same index, has `ok=True` in all 14, and the 14 path maps are identical. | that all 14 encoders see exactly the same clips — the property that made A's cross-encoder comparison legitimate. | **HARD.** Any mismatch aborts. |
| **V6** | **Null band.** Two **disjoint** neutral-only sets of 18 from the 40-clip neutral pool, matched to `M_s` by D-DUR, scored as arms; repeated over **R = 200** random disjoint splits. Report the distribution of \|ΔEER\| per encoder per condition. | how far EER moves when **nothing but the clip draw** changes. | **CALIBRATION, and binding on interpretation:** an arm difference below the **95th percentile** of this null is **not interpretable** as a composition effect, whatever its bootstrap interval says. Stated in the results for every comparison. |
| **V3** | **Dose curve.** Neutral-only arms at N = 6, 12, 18 (≈ 12 / 25 / 38 s), each minutes-matched within its own band. Fit ΔEER per second of enrollment audio. | that the pipeline responds to enrollment duration at all, and **how much** — which converts the recorded trap into a number. | **CALIBRATION.** The measured slope × 0.5 s is reported as the **residual-mismatch bound**: the largest EER movement the ±0.5 s tolerance of D-DUR could possibly produce. If that bound is not comfortably below the smallest effect claimed in §9, the claim is withdrawn. |

**V3 and V6 are reported whatever they show.** If V3 finds no dose response,
that is reported as "this pipeline is insensitive to enrollment duration in the
range tested", and it is *not* used to argue the trap was imaginary — it would
instead mean the trap cannot be calibrated here, which is a weaker position and
must be described as one.

## 9. Statistics — frozen

**Estimator.** EER on cosine-to-centroid scores. Pooled expressive EER is
computed over the 5 expressive conditions together, exactly as
`integrity_pass.py: build` does.

**Resampling unit — the vertex bootstrap, reused not reinvented.** The trial
list is a directed graph on the 8 speakers: genuine trials are self-loops,
impostor trials are the ordered edges. Draw the 8 vertices with replacement; a
speaker drawn `m_s` times enters their genuine trials with weight `m_s` and the
impostor edge (e→t) with weight `m_e · m_t`; **a speaker not drawn contributes
to neither side.** This is `eer_w(..., dyadic=True)` from `integrity_pass.py`,
imported rather than re-implemented. **B = 20,000** draws, `BOOT_SEED`.

Resampling *enrollment* speakers only — the scheme this project used before the
integrity pass — is **banned**: it produced intervals up to 1.58× too narrow and
cost two claims.

**Pairing.** Arms are compared on identical trials, so every comparison is a
**paired bootstrap CI on the difference**, computed on the **same draws** for
both arms. Overlap of marginal intervals is **not** evidence of no difference
and may not be used (`DECISIONS.md`, method error, 2026-08-28 late).

**p-values** by CI inversion with +1 smoothing (`integrity_pass.py: boot_p`).
The p-floor at B = 20,000 is 1e-4; the strictest Holm threshold below is
0.05/70 = 7.1e-4, so no test is resolution-limited.

**Declared families, fixed before any arm is scored. Holm–Bonferroni inside
each, family-wise α = 0.05.**

| family | comparisons | n |
|---|---|---|
| **F1 confirmatory (H1)** | `mixed6` − `neutral`, pooled expressive EER, one per encoder | **14** |
| **F2 confirmatory (H2)** | `only_s` − `neutral` at condition *s*, per encoder × state | **70** |
| **F3 confirmatory (H3)** | `mixed6` − `neutral` on `NeutralHeldout`, per encoder, two-sided | **14** |
| **E1 exploratory** | `only_s` − `neutral` at condition *c ≠ s*, per encoder | 280 |
| **E2 exploratory** | every effect above, per speaker | descriptive |

Exploratory families carry **no** confirmatory claim and their Holm results are
reported for completeness only. Correcting a reported subset of a family instead
of the whole family is banned (`INTEGRITY_PASS.md`).

**Effect sizes.** Absolute ΔEER, and the **recovery fraction**

```
recovery = (EER[neutral-enroll, condition c] − EER[arm, condition c])
           ------------------------------------------------------------
           (EER[neutral-enroll, condition c] − EER[neutral-enroll, NeutralHeldout])
```

— "what share of the expressive loss did this composition give back", each with
its own bootstrap interval. **It is a ratio of two noisy quantities**, so it is
reported as **undefined and omitted** whenever the denominator's 95% interval
includes zero. Ratio drift is one of the four faults `check_design` exists to
catch; it is not going to be introduced here by the analysis itself.

**Banned outputs, carried forward:** "× null band" as an effect size (it is a
standard error and shrinks as 1/√n); "proves"; "causes"; an unqualified "best";
any absolute comparison against VoxCeleb figures.

**Required vocabulary:** **established** only where a Holm-corrected paired
interval excludes zero *and* the effect exceeds the V6 null band; **suggestive**
otherwise.

## 10. ⚠️ FALSIFICATION CLAUSE — pre-committed

**H1 is falsified if, at matched minutes and matched clip counts, fewer than
7 of the 14 encoders show a Holm-corrected paired interval for
`mixed6` − `neutral` that excludes zero in the negative (improving) direction.**

**H2 is falsified if fewer than 35 of the 70 matched-state comparisons survive
Holm in the improving direction.**

If either is falsified, then:

1. `RESULTS_D.md` opens with the heading **"CLEAN NEGATIVE"** and the sentence
   *"expressive enrollment does not recover the expressive loss in this corpus,
   at matched minutes."* That wording is approved in advance so it cannot be
   softened after the fact.
2. **No subgroup, condition, encoder or speaker may be promoted to a headline to
   rescue it.** A single encoder surviving correction is a footnote. Selecting
   the best-performing arm after seeing the results is banned — the winner's
   curse cost this project retraction 7 already.
3. The number of encoders in each direction is reported **regardless of sign**,
   as is the pooled point estimate with its interval.
4. A clean negative is a **publishable result and is treated as one.** It says
   the deployment advice "enrol on expressive material" is not supported, which
   is worth as much to a reader as the advice would have been.

Symmetrically: a positive result requires **both** the corrected interval and
the V6 null band to be cleared. Direction alone is not a result.

## 11. What Experiment D cannot answer

Stated here so it cannot be quietly omitted later. All of §"WHAT THE EXISTING
DATA CANNOT ANSWER" in `RESET.md` still applies, plus four specific to D:

1. **Absolute error rates.** Enrollment and test share a recording session, and
   in the matched-state arms they share a vocal state as well — **easier than
   any deployment.** D's numbers are relative, between its own arms, only.
2. **Whether ~38 s is the right enrollment budget.** D fixes it to make the arms
   comparable. A minutes *dose* sweep crossed with composition is a different
   experiment and is **explicitly not run here.**
3. **Whether a user would tolerate being asked to shout during enrollment.**
   That is a product question and no measurement in this project speaks to it.
4. **Generalisation.** 8 speakers, one studio, one session, one director, acted
   emotions. Everything here is a claim about eight people.

## 12. Outputs, and the order they are produced

| step | script | writes | precondition |
|---|---|---|---|
| 1 | `build_enroll_d.py` | `enroll_d.json`, `trials_d.jsonl`, `ENROLL_D.md` | this protocol frozen |
| 2 | `validate_d.py` | `VALIDATION_D.md`, `validate_d.log` | step 1 |
| 3 | `score_d.py` | `scores_d.csv` | **V1, V2, V4, V5 all PASS** |
| 4 | `analyze_d.py` | `RESULTS_D.md`, `analyze_d.log` | step 3, and V6 null band computed |

`ENROLL_D.md` must contain, per speaker and per arm: N, total seconds,
deviation from `M_s`, mean clip duration, the KS statistic against the
neutral-only arm, and the phrase-overlap rate. **A reader must be able to
verify D-DUR from that table without running anything.**

Every script carries the memory guard (`ctypes` + `GlobalMemoryStatusEx`,
`os._exit(97)` under 6 GB free) — standing rule for this directory. `trials.jsonl`,
`enrollment.json` and `scores.csv` are opened **read-only**.

## 13. Freeze

Nothing in this document was written with knowledge of any D result. The
quantities that were measured before freezing are **metadata only** — WAV header
durations, path lists, phrase identifiers, pool sizes, and the eight embedding
failures — and they appear in §4, §6 and §7 so that the feasibility of every
frozen constant can be checked. **No embedding was read, no centroid built, no
score computed, and no error rate calculated for any arm before this line.**

---

## AMENDMENT LINE — everything below appends, with a date. Nothing above is edited.

### 2026-08-29, amendment 1 — a constant in §6.4 was mis-derived. Corrected before any arm was scored.

§6 rule 4 calls **KS > 0.34** "the 95% critical value for n = m = 18". That is
wrong arithmetic. The two-sample KS critical value at α = 0.05 is
`1.36 · sqrt((n+m)/(n·m))` = `1.36 · sqrt(36/324)` = **0.453**.

**0.34 is retained as the reporting trigger**, and it is now correctly labelled:
it is a **deliberately conservative threshold**, stricter than the 95% critical
value, chosen so that a shape mismatch is flagged before it reaches
significance. Both numbers are reported per speaker-arm in `ENROLL_D.md`: the
realised KS, the conservative trigger 0.34, and the true critical value 0.453.

Nothing was measured between the freeze and this amendment. The correction
tightens nothing and loosens nothing — 0.34 was and remains the stricter of the
two — it removes a false statistical justification for a number that is in fact
a judgement call, and says so.

### 2026-08-29, amendment 2 — V6's null band as specified is arithmetically unattainable. Retargeted before any arm was scored.

§8 V6 asks for **two disjoint** neutral-only sets of 18, **each matched to
`M_s`**, drawn from the 40-clip neutral pool. That cannot be satisfied. Two
disjoint sets at `M_s` consume `2·M_s` seconds and leave 4 clips that must carry
the remainder: for Chrisa that is 11.8 s across 4 clips, a mean of 2.95 s
against a pool mean of 2.11 s and a pool maximum of 3.05 s. The draw would be
forced onto the four longest clips in the pool, which is not a random re-draw
and would understate the null band.

**Correction.** V6 draws two disjoint 18-clip sets **matched to each other**
within ±0.5 s, at the per-speaker target

```
T_s = 18 × (mean duration of that speaker's 40-clip neutral pool)
```

which leaves exactly 4 clips at the pool mean and is therefore attainable for
every speaker by construction. Matching the two sets *to each other* is what the
null band actually requires — it measures EER movement when nothing but the clip
draw changes.

**Consequence, reported not hidden:** the null band is measured at `T_s` while
the arms sit at `M_s`, and `|T_s − M_s|` is reported per speaker in
`VALIDATION_D.md`. The V3 dose slope converts that offset into an EER bound; if
that bound is not small against the null band itself, V6 is reported as
mis-calibrated rather than used.

V3's per-N tolerance, unspecified in §8, is implemented proportionally:
target `M_s · N/18`, tolerance `0.5 · N/18` seconds.

### 2026-08-29, amendment 3 — POST-HOC CONTROL: expressiveness versus acoustic diversity. Declared before it was computed; results were already known.

**This amendment is written AFTER the F1 result was seen. It is therefore not
confirmatory and is labelled a CONTROL everywhere it appears.** What is fixed
here — the arms, the selection rule, the duration constraint and above all the
reading rule — was fixed before the control was computed.

**The gap it closes, and it is a real one.** `mixed6` differs from `neutral` in
two ways at once, not one: it contains **expressive** material, and it has more
**acoustic spread**. The experiment as designed cannot tell those apart, and the
project's own calibration says why that matters — clip selection alone moves EER
0.007–0.037 while the weakest F1 effect is 0.025. If spread is doing the work,
the instruction is *"enrol on varied clips"*, which is a different product built
on the same data.

**Two control arms, both NEUTRAL-ONLY**, both 18 clips, both within ±0.5 s of the
same `M_s`, both drawn from the frozen 40-clip neutral enrollment pool — which
contains no test clip, so the trial subset is untouched and every existing arm
stays paired:

| arm | selection |
|---|---|
| `neutral_spread` | the 18 neutral clips with **maximum** embedding dispersion |
| `neutral_tight` | the 18 neutral clips with **minimum** embedding dispersion |

**Dispersion** is `1 − ‖c‖²` where `c` is the mean of the selected unit-norm
embeddings — exactly the mean squared distance of the set to its own centroid.
Maximising it is minimising `‖c‖`.

**Selection is per-encoder, in that encoder's own space.** That deliberately
gives the diversity hypothesis its **best possible shot**: each encoder gets the
most spread-out neutral set that exists for it. If even that fails to reproduce
the gain, the conclusion is strong. The cost is that selection uses the same
embedding that scores the trial, so `neutral_tight` is run as the other bracket:
if EER tracks dispersion at all, the two arms must fall on opposite sides of
`neutral`.

**PRE-COMMITTED READING RULE.** Let `G` = median over encoders of
ΔEER(`mixed6` − `neutral`), the gain to be explained, and `S` = median over
encoders of ΔEER(`neutral_spread` − `neutral`). Recovery share = `S / G`.

- **`S/G` ≥ 0.50** → **the instruction is "use varied clips", not "use expressive
  clips".** The expressive framing in `RESULTS_D.md`, `DECISIONS.md`,
  `START_HERE.md` and project memory is downgraded to a diversity finding.
  Committed in advance so it cannot be argued away afterwards.
- **`S/G` < 0.50 AND `mixed6` − `neutral_spread` negative on ≥ 8 of 14 encoders
  while clearing the null band** → within-neutral spread does **not** substitute
  for across-state coverage. The expressive framing stands, with the confound
  now tested rather than assumed.
- **Anything else** → reported as **indeterminate**, and the F1 claim is
  restated as "composition or diversity, not separated".

**Declared in advance as a limit of the control:** if `mixed6`'s dispersion lies
far outside the range any neutral-only set can reach, then the two hypotheses are
not separable by this manipulation, and that is reported as the finding instead
of a verdict. The achieved dispersion of all four arms is reported either way.
