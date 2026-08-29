# Verification of the third-party VoxCeleb1-O figures

**2026-08-29. Thread A. Every published figure quoted in `PAPER_DRAFT.md` §4 and
§5.1b, checked against its source.**

These were the only numbers in the paper with no provenance in this repository —
carried over from model cards into earlier notes and never checked. Verification
found **two mis-attributions and four missing figures**, and confirmed the rest.

---

## Sources consulted

| source | what it provides |
|---|---|
| [ReDimNet paper, arXiv 2407.18223, Table 4](https://arxiv.org/html/2407.18223v1) | Vox1-O EER for b0–b6, all with large-margin fine-tuning |
| [IDRnD/redimnet EVALUATION.md](https://github.com/IDRnD/redimnet/blob/master/EVALUATION.md) | per-checkpoint figures including the VoxBlink2 M/S models, split by training regime |
| [speechbrain/spkrec-ecapa-voxceleb model card](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) | ECAPA-TDNN VoxCeleb1-test (cleaned) |
| ReDimNet2, arXiv 2603.11841 (via the paper's own abstract) | ReDimNet2-b6 |

---

## Result

| checkpoint in our panel | regime we ran | figure the paper quoted | verified figure | verdict |
|---|---|---|---|---|
| `redimnet_b2` | **ptn** | 0.57% | **none published for ptn** | ⛔ **MIS-ATTRIBUTED** — 0.57% is the `ft_lm` figure |
| `redimnet_b6` | **ptn** | 0.40% | **none published for ptn** | ⛔ **MIS-ATTRIBUTED** — 0.40% is the `ft_lm` figure |
| `redimnet_b6_lm` | ft_lm | 0.40% | **0.40%** | ✅ correct |
| `redimnet_b3` | ft_lm | — | **0.50%** | ➕ recovered |
| `redimnet_b5` | ft_lm | — | **0.43%** | ➕ recovered |
| `redimnet_b3_ptn` | ptn | — | none published | ✅ correctly left blank |
| `redimnet_b5_ptn` | ptn | — | none published | ✅ correctly left blank |
| `redimnet2_b6` | ft_lm | 0.29% | **0.287%** | ✅ correct |
| `redimnet_M_vb2` | ft_mix | 0.835% | **0.835%** | ✅ correct |
| `redimnet_M_vb2_ptn` | **ptn** | 1.319% | **1.319%** (ptn, vb2) | ✅ correct |
| `redimnet_S_vb2` | ft_mix | — | **0.936%** | ➕ recovered |
| `redimnet_S_vb2_ptn` | ptn | — | **1.542%** (ptn, vb2) | ➕ recovered |
| `ecapa` | — | ~1.0% | **0.80%** (VoxCeleb1-test cleaned) | ⚠️ was imprecise; corrected |
| `campplus` | — | — | none — vendor declares no benchmark | ✅ correctly blank |

**The key structural fact, and it is not in the paper:** the ReDimNet authors
publish Vox1-O figures for the **large-margin fine-tuned** checkpoints only. For
b2, b3, b5 and b6 **there is no published pretrain-only figure at all.** The
paper's §4 table implied otherwise for two rows.

---

## Does this break §5.1b?

**No.** §5.1b names two specific models:

> "ReDimNet2-b6 holds the best published VoxCeleb1-O figure in the panel (0.29%)
> and places eighth here; ReDimNet-M/ptn holds among the worst published figures
> (1.319%) and places first."

Both are correctly matched to their own checkpoints — ReDimNet2-b6 is `ft_lm` and
0.287% is its figure; ReDimNet-M/ptn is pretrain-only and 1.319% is the
pretrain-only figure. **The rank-does-not-transfer claim stands on correctly
attributed numbers.**

What was wrong was two rows of the §4 inventory table, which is fixed rather than
defended.

---

## Parameter counts disagree with the source, and we keep ours

| model | our registry | published | difference |
|---|---|---|---|
| b2 | 5.07 M | 4.7 M | +8% |
| b3 | 3.23 M | 3.0 M | +8% |
| b5 | 7.66 M | 9.2 M | **−17%** |
| b6 | 15.02 M | 15.0 M | ~0 |

Ours were counted from the loaded `state_dict`, so they describe the object we
actually ran; the published ones may exclude a classifier head or count a
different variant. **b5 disagrees by 17% and that is not a rounding difference.**

We keep the measured counts, because the paper's claim is about the models we
scored, and we now state in §4 that they are measured rather than quoted. The
Spearman correlation in §5.1b (rho = +0.135) uses the measured counts. It does
not depend on b5: the ordering it describes is driven by the 20.8 M model ranking
13th and a 4.81 M model ranking 1st.

---

## What changed in the paper

1. §4 table: `redimnet_b2` and `redimnet_b6` published-figure cells emptied — no
   pretrain-only figure exists.
2. §4 table: b3 0.50%, b5 0.43%, S/ft_mix 0.936%, S/ptn 1.542% filled in.
3. §4 table: ECAPA-TDNN "~1.0%" → **0.80%**, with the protocol named.
4. §4: a **regime column** added, because the published figures are regime-specific
   and conflating them is exactly the error found here.
5. §4 footnote rewritten: figures are now sourced, and the note records that no
   pretrain-only b-series figure is published.
6. §4: parameter counts stated as measured from the checkpoint, with the b5
   discrepancy recorded.

**No result changed. No claim was weakened or strengthened.** This was a
provenance defect and it is now closed.
