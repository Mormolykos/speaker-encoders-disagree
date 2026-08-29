# RESULTS — Experiment D: H1 ESTABLISHED, H2 FALSIFIED BY ITS OWN BAR

Pre-registered in `PROTOCOL_D.md`, frozen before any embedding was read. Validated in `VALIDATION_D.md` before any arm was scored. No new audio, no GPU, no training.

## The answer, in four lines

1. **Enrolling on all six states beats enrolling on neutral only, on all 14 of 14 encoders**, every one Holm-corrected and every one clearing its own pre-measured null band. Pooled expressive EER falls by 0.025 to 0.106, against a null band of 0.007–0.020.
2. **The benefit is state-specific, not a general effect of expressive audio.** Enrolling on one expressive state helps that state and slightly *harms* the others (E1). `mixed6` wins by covering all of them thinly, not by being expressive.
3. **It costs something on calm speech.** 10 of 14 encoders get worse on held-out neutral under mixed enrollment, none surviving Holm — suggestive, not established, and pointing the way a deployment would feel it.
4. **H2 — the matched-state hypothesis — is falsified by its pre-registered bar, and the reason is power, not direction.** All 70 point estimates improve. The bar stands as written.

## What was compared

Seven enrollment compositions, each **18 clips** and each within **±0.5 s** of the same per-speaker total, differing only in emotional composition. Every arm was scored on **identical trials** (3616 of them), so every comparison is paired.

| arm | enrollment |
|---|---|
| `neutral` | 18 neutral clips — the baseline, re-measured here, never quoted from Experiment A |
| `mixed6` | 3 clips from each of the six states |
| `only_Angry` | 18 angry clips |
| `only_Happy` | 18 happy clips |
| `only_Scared` | 18 scared clips |
| `only_Shouting` | 18 shouting clips |
| `only_Whisper` | 18 whisper clips |

## The resolution limit, measured before the arms were scored

Two calibration numbers from `VALIDATION_D.md`, and they frame every result below:

- **Enrollment duration is nearly inert here.** Across 13 s → 38 s of neutral enrollment, EER moves a median of **0.00015 per second**. The ±0.5 s tolerance of the duration-matching rule can therefore move EER by at most **0.00008**.
- **The clip draw is not inert at all.** Holding composition constant and redrawing the enrollment clips moves EER by up to **0.0200** pooled (95th percentile, 200 redraws), and up to **0.0374** in a single condition.

**So the confound this experiment was built to avoid is roughly a hundred times smaller than the noise it has to see through.** Equalising minutes was cheap and correct, and it is not what limits the answer. What limits the answer is that an 18-clip centroid is a noisy object. Any effect below the null band is not interpretable as composition, whatever its interval says — that rule was fixed in advance.

## F1 (confirmatory, 14 tests) — mixed six-state enrollment, pooled expressive

ΔEER = `mixed6` − `neutral`. **Negative means expressive enrollment helped.** Holm–Bonferroni within the family of 14, family-wise α = 0.05.

| encoder | EER neutral | EER mixed6 | ΔEER | 95% CI | p | Holm | null band | verdict |
|---|---:|---:|---:|---|---:|---|---:|---|
| `campplus` | 0.2298 | 0.1233 | -0.1065 | [-0.1354, -0.0707] | 0.0001 | yes | 0.0200 | **established** |
| `ecapa` | 0.1452 | 0.0452 | -0.1000 | [-0.1298, -0.0516] | 0.0001 | yes | 0.0156 | **established** |
| `redimnet2_b6` | 0.0875 | 0.0267 | -0.0608 | [-0.0906, -0.0187] | 0.0003 | yes | 0.0108 | **established** |
| `redimnet_M_vb2` | 0.0594 | 0.0250 | -0.0344 | [-0.0669, -0.0093] | 0.0020 | yes | 0.0094 | **established** |
| `redimnet_M_vb2_ptn` | 0.0452 | 0.0200 | -0.0252 | [-0.0571, -0.0072] | 0.0029 | yes | 0.0067 | **established** |
| `redimnet_S_vb2` | 0.0825 | 0.0250 | -0.0575 | [-0.0805, -0.0188] | 0.0013 | yes | 0.0092 | **established** |
| `redimnet_S_vb2_ptn` | 0.0738 | 0.0265 | -0.0473 | [-0.0766, -0.0138] | 0.0020 | yes | 0.0094 | **established** |
| `redimnet_b2` | 0.1325 | 0.0390 | -0.0935 | [-0.1285, -0.0399] | 0.0001 | yes | 0.0113 | **established** |
| `redimnet_b3` | 0.1015 | 0.0327 | -0.0688 | [-0.1047, -0.0258] | 0.0006 | yes | 0.0121 | **established** |
| `redimnet_b3_ptn` | 0.1156 | 0.0344 | -0.0813 | [-0.1169, -0.0315] | 0.0010 | yes | 0.0123 | **established** |
| `redimnet_b5` | 0.0921 | 0.0219 | -0.0702 | [-0.0943, -0.0263] | 0.0004 | yes | 0.0111 | **established** |
| `redimnet_b5_ptn` | 0.1046 | 0.0233 | -0.0813 | [-0.1134, -0.0288] | 0.0001 | yes | 0.0137 | **established** |
| `redimnet_b6` | 0.0658 | 0.0202 | -0.0456 | [-0.0810, -0.0138] | 0.0022 | yes | 0.0096 | **established** |
| `redimnet_b6_lm` | 0.0608 | 0.0187 | -0.0421 | [-0.0671, -0.0177] | 0.0022 | yes | 0.0096 | **established** |

**14 of 14** encoders improve with a Holm-corrected interval excluding zero. **14 of 14** also exceed the null band. The pre-registered bar for H1 was **7 of 14**.

### Is that expressiveness, or just acoustic diversity? — see `CONTROL_D.md`

`mixed6` differs from `neutral` in two ways at once: expressive material, and more acoustic spread. F1 alone cannot separate them. A post-hoc control (`PROTOCOL_D.md` amendment 3, reading rule fixed before it was computed) built **neutral-only** arms at maximum and minimum embedding dispersion, matched on minutes and count.

**Result: pushing a neutral-only set to maximum spread raises dispersion ~17% and moves EER by +0.0019 — a recovery share of −3% against a pre-committed bar of 50%.** `mixed6` stays ahead of it on 14 of 14 encoders under Holm and the null band. Within the range a neutral-only set can reach, **dispersion does nothing; composition does the work.** The control's declared limit and the two findings that close it are in `CONTROL_D.md`.

## F2 (confirmatory, 70 tests) — matched-state enrollment

ΔEER = `only_s` − `neutral`, tested on condition *s* — the strongest form of the hypothesis: enrol on exactly the state you will be tested in. Holm within the family of 70.

`•` Holm-corrected interval excludes zero · `★` also exceeds the null band · `+` worse than neutral enrollment.

| encoder | Angry | Happy | Scared | Shouting | Whisper |
|---|---:|---:|---:|---:|---:|
| `campplus` | -0.1479★ | -0.0999 | -0.1791★ | -0.2439★ | -0.1490★ |
| `ecapa` | -0.0938 | -0.1250 | -0.0999 | -0.1791★ | -0.0865★ |
| `redimnet2_b6` | -0.0698 | -0.0781 | -0.0938 | -0.0960★ | -0.0541 |
| `redimnet_M_vb2` | -0.0469 | -0.0519 | -0.0709 | -0.0770 | -0.0374 |
| `redimnet_M_vb2_ptn` | -0.0312 | -0.0385 | -0.0480 | -0.0541 | -0.0363 |
| `redimnet_S_vb2` | -0.0552 | -0.0636 | -0.0781 | -0.0988 | -0.0625 |
| `redimnet_S_vb2_ptn` | -0.0324 | -0.0480 | -0.0843 | -0.0999 | -0.0564 |
| `redimnet_b2` | -0.0698 | -0.1155 | -0.1032 | -0.1635★ | -0.0625 |
| `redimnet_b3` | -0.0552 | -0.1010 | -0.0926 | -0.1083 | -0.0865 |
| `redimnet_b3_ptn` | -0.0698 | -0.1189 | -0.1021 | -0.1261★ | -0.0709 |
| `redimnet_b5` | -0.0770 | -0.0865 | -0.0999 | -0.1044★ | -0.0720 |
| `redimnet_b5_ptn` | -0.0781 | -0.0999 | -0.1032 | -0.1166 | -0.0720 |
| `redimnet_b6` | -0.0469 | -0.0698 | -0.0781 | -0.0686 | -0.0385 |
| `redimnet_b6_lm` | -0.0530 | -0.0519 | -0.0698 | -0.0759 | -0.0530 |

**10 of 70** cells improve under Holm; **10 of 70** also clear the null band. The pre-registered bar for H2 was **35 of 70**, so **H2 is falsified by its own criterion.**

⚠️ **Read that carefully, because the obvious reading is wrong.** **All 70 of 70** point estimates are in the improving direction, and several are the largest effects anywhere in this experiment (`campplus` on Shouting, -0.2439). What fails is not the direction but the **power**: F1 pools five conditions (640 genuine trials) while F2 tests one at a time (128 genuine), against a family five times larger. The pre-registered bar of 35/70 was set without accounting for that, and it is not adjusted after the fact.

The diagnostic that settles it: run the SAME per-condition test on `mixed6`, which sails through F1. Per condition it survives Holm in only **2 of 70** cells while 70 of 70 point estimates improve — the same pattern. **So the F1/F2 gap is trial count, not substance, and no sentence anywhere may claim that mixed enrollment beats matched-state enrollment.**

## F3 (confirmatory, 14 tests) — what mixed enrollment costs on neutral speech

Two-sided. A composition that helps expression but wrecks neutral speech is a trade, not an instruction, and the trade has to be priced.

| encoder | EER neutral-enroll | EER mixed6 | ΔEER | 95% CI | p | Holm |
|---|---:|---:|---:|---|---:|---|
| `campplus` | 0.0273 | 0.0693 | +0.0420 | [+0.0165, +0.0595] | 0.0049 | no |
| `ecapa` | 0.0029 | 0.0244 | +0.0216 | [+0.0000, +0.0366] | 0.1334 | no |
| `redimnet2_b6` | 0.0000 | 0.0097 | +0.0097 | [+0.0000, +0.0204] | 0.9231 | no |
| `redimnet_M_vb2` | 0.0000 | 0.0000 | +0.0000 | [+0.0000, +0.0000] | 1.0000 | no |
| `redimnet_M_vb2_ptn` | 0.0000 | 0.0000 | +0.0000 | [+0.0000, +0.0000] | 1.0000 | no |
| `redimnet_S_vb2` | 0.0000 | 0.0040 | +0.0040 | [+0.0000, +0.0060] | 1.0000 | no |
| `redimnet_S_vb2_ptn` | 0.0000 | 0.0000 | +0.0000 | [+0.0000, +0.0000] | 1.0000 | no |
| `redimnet_b2` | 0.0000 | 0.0216 | +0.0216 | [+0.0000, +0.0413] | 0.2728 | no |
| `redimnet_b3` | 0.0000 | 0.0040 | +0.0040 | [+0.0000, +0.0087] | 0.9478 | no |
| `redimnet_b3_ptn` | 0.0000 | 0.0068 | +0.0068 | [+0.0000, +0.0148] | 1.0000 | no |
| `redimnet_b5` | 0.0000 | 0.0068 | +0.0068 | [+0.0000, +0.0127] | 0.4991 | no |
| `redimnet_b5_ptn` | 0.0029 | 0.0108 | +0.0079 | [+0.0000, +0.0218] | 0.5361 | no |
| `redimnet_b6` | 0.0000 | 0.0040 | +0.0040 | [+0.0000, +0.0083] | 1.0000 | no |
| `redimnet_b6_lm` | 0.0000 | 0.0000 | +0.0000 | [+0.0000, +0.0000] | 1.0000 | no |

10 of 14 encoders are worse on neutral speech under mixed enrollment, 0 of them with a Holm-corrected interval excluding zero.

**The one to watch is `campplus`** — the encoder inside a shipped TTS — at +0.0420 on neutral speech, p = 0.0049. Its uncorrected interval excludes zero and Holm's rank-1 threshold here is 0.0036, so it misses by a hair. Under the vocabulary rule that is **suggestive, not established** — but it is the direction a deployment would feel, and it is the price of the F1 gain: mixing expressive material into enrollment costs a little accuracy on calm speech.

## E1 (exploratory) — is the benefit specific to the state you enrolled on?

This is the diagnostic that says what the mechanism is. Each row is an enrollment state, each column a test condition; the cell is the median ΔEER across the 14 encoders, against neutral-only enrollment. **The diagonal is matched-state enrollment; everything off it is transfer.** Exploratory — no confirmatory claim is made from this table.

| enrolled on ↓ / tested on → | Angry | Happy | Scared | Shouting | Whisper |
|---|---:|---:|---:|---:|---:|
| **Angry** | **-0.0625** | +0.0271 | -0.0078 | -0.0463 | +0.0385 |
| **Happy** | +0.0343 | **-0.0823** | -0.0619 | -0.0452 | +0.0438 |
| **Scared** | +0.0307 | -0.0558 | **-0.0932** | -0.0421 | +0.0312 |
| **Shouting** | +0.0073 | -0.0120 | -0.0312 | **-0.1021** | +0.0312 |
| **Whisper** | +0.0276 | +0.0156 | +0.0126 | -0.0193 | **-0.0625** |
| **`mixed6`** (3 of each) | -0.0499 | -0.0703 | -0.0854 | -0.0926 | -0.0276 |

Diagonal median **-0.0823** · off-diagonal median **+0.0099** · off-diagonal cells that improve **9 of 20** · columns where `mixed6` improves **5 of 5**.

**The benefit is state-specific, and that is what makes `mixed6` the result.** Enrolling on one expressive state buys a large improvement in *that* state and roughly nothing anywhere else — the off-diagonal median is +0.0099, i.e. slightly **worse** than neutral-only, and only 9 of 20 transfer cells improve at all. The Whisper column is the clearest case: every non-whisper enrollment makes whispered speech harder, not easier.

So the mechanism is **coverage, not expressiveness**. `mixed6` carries only three clips of each state — a third of what a single-state arm carries — yet it improves **every** expressive condition, because for each test condition it holds some matched material. A single-state arm wins its own column and loses the others; `mixed6` wins them all by a smaller margin, and pooled across conditions that is what F1 measures.

**The deployment reading, and it is the opposite of the intuitive one:** do not try to guess which state a user will be in and enrol them on it. Enrolling on the wrong expressive state is worse than enrolling on calm speech. Spread the enrollment thinly across states instead.

⚠️ **This table is also the held-out-state test, and it caps what F1 may be claimed to mean.** The off-diagonal is enrollment on a state the test never uses — the case a deployed system is in whenever a user does something the enrollment did not anticipate — and there the benefit is +0.0099, i.e. absent. **So the F1 result is not evidence that expressive enrollment generalises. It is evidence that covering the states you will actually be tested on works.** `mixed6` saw all five conditions it was scored on; nothing here says it would help against a sixth.

## Recovery fraction

*What share of the expressive loss did this composition give back?* Reported only where the denominator's interval excludes zero — a ratio of two noisy quantities is otherwise meaningless, and ratio drift is one of the faults `check_design` exists to catch.

| encoder | condition | recovery | 95% CI |
|---|---|---:|---|
| `campplus` | Angry | +67% | [+33%, +98%] |
| `campplus` | Happy | +80% | [+19%, +120%] |
| `campplus` | Scared | +67% | [+27%, +90%] |
| `campplus` | Shouting | +63% | [+33%, +85%] |
| `campplus` | Whisper | +21% | [-9%, +41%] |
| `ecapa` | Angry | +81% | [+53%, +100%] |
| `ecapa` | Happy | +73% | [-6%, +100%] |
| `ecapa` | Scared | +87% | [+34%, +100%] |
| `ecapa` | Shouting | +80% | [+67%, +100%] |
| `ecapa` | Whisper | +44% | [+21%, +62%] |
| `redimnet2_b6` | Scared | +91% | [+58%, +100%] |
| `redimnet2_b6` | Shouting | +78% | [+49%, +98%] |
| `redimnet2_b6` | Whisper | +23% | [-12%, +63%] |
| `redimnet_M_vb2` | Angry | +67% | [+0%, +100%] |
| `redimnet_M_vb2` | Shouting | +81% | [+46%, +100%] |
| `redimnet_M_vb2` | Whisper | +39% | [-41%, +95%] |
| `redimnet_M_vb2_ptn` | Angry | +73% | [-6%, +100%] |
| `redimnet_M_vb2_ptn` | Shouting | +85% | [+45%, +100%] |
| `redimnet_M_vb2_ptn` | Whisper | +39% | [-40%, +100%] |
| `redimnet_S_vb2` | Angry | +72% | [+30%, +100%] |
| `redimnet_S_vb2` | Shouting | +84% | [+51%, +100%] |
| `redimnet_S_vb2` | Whisper | +38% | [-9%, +85%] |
| `redimnet_S_vb2_ptn` | Angry | +52% | [+0%, +100%] |
| `redimnet_S_vb2_ptn` | Shouting | +91% | [+60%, +100%] |
| `redimnet_S_vb2_ptn` | Whisper | +25% | [-24%, +75%] |
| `redimnet_b2` | Angry | +80% | [+38%, +100%] |
| `redimnet_b2` | Happy | +73% | [+11%, +100%] |
| `redimnet_b2` | Shouting | +82% | [+58%, +89%] |
| `redimnet_b2` | Whisper | +37% | [+2%, +74%] |
| `redimnet_b3` | Scared | +85% | [-3%, +100%] |
| `redimnet_b3` | Shouting | +80% | [+46%, +100%] |
| `redimnet_b3` | Whisper | +41% | [+4%, +80%] |
| `redimnet_b3_ptn` | Shouting | +83% | [+62%, +98%] |
| `redimnet_b3_ptn` | Whisper | +40% | [+0%, +77%] |
| `redimnet_b5` | Angry | +72% | [+45%, +100%] |
| `redimnet_b5` | Scared | +86% | [+0%, +100%] |
| `redimnet_b5` | Shouting | +86% | [+62%, +100%] |
| `redimnet_b5` | Whisper | +40% | [-3%, +73%] |
| `redimnet_b5_ptn` | Angry | +85% | [+44%, +130%] |
| `redimnet_b5_ptn` | Shouting | +83% | [+63%, +100%] |
| `redimnet_b5_ptn` | Whisper | +42% | [+6%, +63%] |
| `redimnet_b6` | Shouting | +76% | [+37%, +100%] |
| `redimnet_b6` | Whisper | +18% | [-29%, +59%] |
| `redimnet_b6_lm` | Angry | +84% | [+64%, +100%] |
| `redimnet_b6_lm` | Shouting | +67% | [+38%, +100%] |
| `redimnet_b6_lm` | Whisper | +24% | [-5%, +61%] |

## C1 — the level confound, named in advance (PROTOCOL_D §7.5)

Every shouted clip in this corpus is normalised to exactly −3.31 dBFS while neutral sits at −9 to −21 dBFS (`ATTACK_B_VERDICT.md`). So `only_Shouting` enrols and tests at a matched level and `neutral` does not. Measuring clip level is out of scope by owner instruction, so the pre-registered discriminator is used instead: `mixed6` holds only 3 shouted clips and is level-matched to nothing.

| encoder | `only_Shouting` Δ on Shouting | `mixed6` Δ on Shouting |
|---|---:|---:|
| `campplus` | -0.2439 | -0.1490 |
| `ecapa` | -0.1791 | -0.1479 |
| `redimnet2_b6` | -0.0960 | -0.0792 |
| `redimnet_M_vb2` | -0.0770 | -0.0625 |
| `redimnet_M_vb2_ptn` | -0.0541 | -0.0458 |
| `redimnet_S_vb2` | -0.0988 | -0.0843 |
| `redimnet_S_vb2_ptn` | -0.0999 | -0.0915 |
| `redimnet_b2` | -0.1635 | -0.1406 |
| `redimnet_b3` | -0.1083 | -0.0938 |
| `redimnet_b3_ptn` | -0.1261 | -0.1094 |
| `redimnet_b5` | -0.1044 | -0.0949 |
| `redimnet_b5_ptn` | -0.1166 | -0.0949 |
| `redimnet_b6` | -0.0686 | -0.0530 |
| `redimnet_b6_lm` | -0.0759 | -0.0519 |

## C2 — phrase overlap sensitivity (PROTOCOL_D §7.6)

The corpus is parallel, so enrollment and test phrases cannot be made disjoint. F1 is therefore re-run on the trials whose phrase appears in no arm's enrollment. **Pre-committed criterion: a direction flip means the primary result is content-confounded.**

| encoder | ΔEER full | ΔEER phrase-clean | trials | genuine | direction |
|---|---:|---:|---:|---:|---|
| `campplus` | -0.1065 | -0.1020 | 2394 | 519 | same |
| `ecapa` | -0.1000 | -0.0979 | 2394 | 519 | same |
| `redimnet2_b6` | -0.0608 | -0.0565 | 2394 | 519 | same |
| `redimnet_M_vb2` | -0.0344 | -0.0326 | 2394 | 519 | same |
| `redimnet_M_vb2_ptn` | -0.0252 | -0.0271 | 2394 | 519 | same |
| `redimnet_S_vb2` | -0.0575 | -0.0521 | 2394 | 519 | same |
| `redimnet_S_vb2_ptn` | -0.0473 | -0.0481 | 2394 | 519 | same |
| `redimnet_b2` | -0.0935 | -0.0888 | 2394 | 519 | same |
| `redimnet_b3` | -0.0688 | -0.0612 | 2394 | 519 | same |
| `redimnet_b3_ptn` | -0.0813 | -0.0731 | 2394 | 519 | same |
| `redimnet_b5` | -0.0702 | -0.0673 | 2394 | 519 | same |
| `redimnet_b5_ptn` | -0.0813 | -0.0749 | 2394 | 519 | same |
| `redimnet_b6` | -0.0456 | -0.0443 | 2394 | 519 | same |
| `redimnet_b6_lm` | -0.0421 | -0.0443 | 2394 | 519 | same |

**0 of 14** directions flip on the phrase-clean subset.

## E2 (exploratory, descriptive) — per speaker

Never average a speaker away. ΔEER = `mixed6` − `neutral`, pooled expressive, computed within each speaker. Descriptive only: with one speaker there is no speaker-level resampling, so no interval is quoted.

| speaker | median ΔEER across 14 encoders | encoders improving |
|---|---:|---:|
| Chrisa | -0.0116 | 13/14 |
| Elena | -0.0759 | 14/14 |
| Fotis | -0.0933 | 14/14 |
| Gianna | -0.0098 | 13/14 |
| Giouli | +0.0036 | 3/14 |
| Irini | -0.0384 | 13/14 |
| Pan | -0.0509 | 14/14 |
| Synovia | -0.0500 | 14/14 |

**Giouli does not benefit.** That speaker improves on 3/14 encoders against 13/14 or 14/14 for the rest. With eight speakers that is one person, not a subgroup, and no explanation is offered for it here — but a result that holds for seven of eight speakers is reported as holding for seven of eight, not as holding.

## What this does not say

1. **No number here may be compared with `RESULTS_A.md`, `RESULTS_FINAL.md` or `PAPER_DRAFT.md`.** D enrols on ~38 s where A enrolled on ~85 s and scores 2880 expressive trials where A scored 3,840. The `neutral` arm here is D's own baseline.
2. ⚠️ **The expressive enrollment clips come from the same recording block as the expressive test clips.** They are disjoint clips — validation V4 proves zero leakage — but they were recorded in the same session, in the same state, in one take, by one director. A deployed system enrols today and is tested next month. This is a **stronger** version of the same-session limitation already recorded for Experiment A, it is specific to the arms that win here, and it is not separable in this corpus: there is no second session. **The direction of F1 is solid; its magnitude is an upper bound and must be quoted as one.**
3. **Absolute error rates are not deployment rates.** The near-zero neutral EERs show how much easier this task is than a real one.
4. **Eight speakers, one studio, one director, acted emotions.** This is a claim about eight people.
5. **The enrollment budget is fixed, not optimised.** Whether more expressive audio would behave differently is a dose experiment crossed with composition, and it was explicitly not run.
6. **C1 is not resolved**, only bounded by the `mixed6` discriminator above.
7. **H2 was falsified by a bar set without a power calculation.** The bar stands as written; the reason it failed is stated with it.
