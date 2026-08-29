"""FINAL statistical analysis of the 12-encoder result. Reads scores.csv only.

Runs no model, touches no audio, and adds no new data. The trial manifest was
frozen before any encoder loaded and has not changed.

THE STATISTICAL POINT THAT DRIVES THIS FILE
-------------------------------------------
Every encoder scored IDENTICAL trials. The comparisons are therefore PAIRED,
and the right test is a bootstrap confidence interval on the DIFFERENCE in EER,
not a visual check of whether two marginal intervals overlap. Comparing
overlapping marginal CIs is conservative and misses real differences; it is a
known error and an earlier pass in this project made it.

All bootstraps resample SPEAKERS with replacement, never trials, because trials
share speakers and share clips.

Language used in the output is constrained:
  "established"  the paired 95% CI on the difference excludes zero
  "suggestive"   the point estimate favours one side, the CI includes zero
  no claim       otherwise
The words "proves", "causes" and "best" are not used for anything the intervals
do not carry.
"""
from __future__ import annotations

import csv
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))
sys.path.insert(0, r"<HOME>\Desktop\spkproof\src")

import numpy as np  # noqa: E402

import encoders as E  # noqa: E402
from spkproof.panel import equal_error_rate as _eer_reference  # noqa: E402


def equal_error_rate(genuine, impostor) -> float:
    """Vectorised EER, identical result to spkproof's reference implementation.

    spkproof's version sweeps every observed score in pure Python, which is
    right for a dependency-free library reading one table once. Here it is
    called ~100k times inside bootstraps, and the O(n^2) sweep made the analysis
    take hours. This sorts once and walks the counts: O(n log n), same answer.
    Verified against the reference at import time below.
    """
    g = np.asarray(genuine, dtype=float)
    i = np.asarray(impostor, dtype=float)
    if g.size == 0 or i.size == 0:
        return float("nan")
    thr = np.unique(np.concatenate([g, i]))
    # FRR: genuine strictly below threshold. FAR: impostor at or above.
    frr = np.searchsorted(np.sort(g), thr, side="left") / g.size
    far = (i.size - np.searchsorted(np.sort(i), thr, side="left")) / i.size
    k = int(np.argmin(np.abs(frr - far)))
    return float((frr[k] + far[k]) / 2)


def _self_check() -> None:
    rng = np.random.default_rng(0)
    for _ in range(50):
        a = rng.normal(0.7, 0.2, rng.integers(5, 60)).tolist()
        b = rng.normal(0.3, 0.2, rng.integers(5, 60)).tolist()
        fast, ref = equal_error_rate(a, b), _eer_reference(a, b)
        if abs(fast - ref) > 1e-9:
            raise AssertionError(
                f"vectorised EER disagrees with spkproof reference: "
                f"{fast} vs {ref}")


_self_check()

N_BOOT = 3000
SEED = 20260828
CONDS = ["NeutralHeldout", "Happy", "Angry", "Scared", "Whisper", "Shouting"]
EXPRESSIVE = [c for c in CONDS if c != "NeutralHeldout"]


def load():
    rows = [r for r in csv.DictReader(open(DATA / "scores.csv", encoding="utf-8"))
            if r["analysis"] == "A"]
    enc = [e for e in E.ALL if e in rows[0]]
    return rows, enc


def by_speaker(rows, enc, conds):
    """speaker -> (genuine scores, impostor scores) pooled over `conds`."""
    out: dict[str, tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
    for r in rows:
        if r["condition"] not in conds or r.get(enc, "") == "":
            continue
        try:
            v = float(r[enc])
        except ValueError:
            continue
        s = r["enroll_speaker"]
        (out[s][0] if r["label"] == "genuine" else out[s][1]).append(v)
    return dict(out)


def eer_of(bs) -> float:
    g = [v for gs, _ in bs.values() for v in gs]
    i = [v for _, is_ in bs.values() for v in is_]
    return equal_error_rate(g, i)


def paired_diff_ci(rows, a: str, b: str, conds, n=N_BOOT, seed=SEED):
    """Bootstrap CI on EER(a) - EER(b) over the SAME resampled speakers.

    Negative means `a` has the lower error. If the interval excludes zero the
    difference is established at this sample size; otherwise it is not.
    """
    ba, bb = by_speaker(rows, a, conds), by_speaker(rows, b, conds)
    speakers = sorted(set(ba) & set(bb))
    if len(speakers) < 3:
        return (float("nan"),) * 3
    point = eer_of(ba) - eer_of(bb)
    rng = random.Random(seed)
    diffs = []
    for _ in range(n):
        pick = [speakers[rng.randrange(len(speakers))] for _ in speakers]
        ga = [v for s in pick for v in ba[s][0]]
        ia = [v for s in pick for v in ba[s][1]]
        gb = [v for s in pick for v in bb[s][0]]
        ib = [v for s in pick for v in bb[s][1]]
        if ga and ia and gb and ib:
            d = equal_error_rate(ga, ia) - equal_error_rate(gb, ib)
            if d == d:
                diffs.append(d)
    if not diffs:
        return (point, float("nan"), float("nan"))
    diffs.sort()
    return (point, diffs[int(len(diffs) * 0.025)],
            diffs[min(len(diffs) - 1, int(len(diffs) * 0.975))])


def verdict(point, lo, hi, a, b) -> str:
    if lo != lo:
        return "no test (too few speakers)"
    if hi < 0:
        return f"ESTABLISHED: {a} lower than {b}"
    if lo > 0:
        return f"ESTABLISHED: {b} lower than {a}"
    side = a if point < 0 else b
    return f"suggestive only ({side} lower), interval includes 0"


def marginal_ci(rows, enc, conds, n=N_BOOT, seed=SEED):
    bs = by_speaker(rows, enc, conds)
    speakers = sorted(bs)
    point = eer_of(bs)
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [speakers[rng.randrange(len(speakers))] for _ in speakers]
        g = [v for s in pick for v in bs[s][0]]
        i = [v for s in pick for v in bs[s][1]]
        if g and i:
            v = equal_error_rate(g, i)
            if v == v:
                vals.append(v)
    vals.sort()
    return (point, vals[int(len(vals) * 0.025)],
            vals[min(len(vals) - 1, int(len(vals) * 0.975))]) if vals else (point,) * 3


def main():
    rows, enc = load()
    L: list[str] = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    out("=" * 100)
    out("EXPERIMENT A — FINAL ANALYSIS. 12 encoders, identical frozen trials.")
    out("Paired bootstrap on the DIFFERENCE; speakers resampled, never trials.")
    out("=" * 100)
    out()

    # ---------------- 1. marginal, pooled over expressive conditions ----------
    out("1. POOLED OVER THE FIVE EXPRESSIVE CONDITIONS (neutral excluded)")
    out(f"{'encoder':22s}{'params':>8s}  {'corpus':<12s}{'EER':>8s}  95% CI")
    out("-" * 74)
    marg = {}
    for e in enc:
        p, lo, hi = marginal_ci(rows, e, EXPRESSIVE)
        marg[e] = p
        out(f"{e:22s}{E.REGISTRY[e]['params_m']:8.2f}  "
            f"{E.TRAINING_CORPUS.get(e,'?')[:12]:<12s}{p:8.3f}  [{lo:.3f}, {hi:.3f}]")
    out()

    ranked = sorted(enc, key=lambda e: marg[e])
    ref = ranked[0]
    out(f"Lowest point estimate: {ref} ({marg[ref]:.3f}). Every comparison below is")
    out("PAIRED against it, which is the correct test for identical trials.")
    out()

    # ---------------- 2. paired vs the leader ----------------
    out("2. PAIRED COMPARISONS AGAINST " + ref.upper())
    out(f"{'encoder':22s}{'dEER':>8s}  {'95% CI of difference':<24s}verdict")
    out("-" * 100)
    for e in ranked[1:]:
        p, lo, hi = paired_diff_ci(rows, e, ref, EXPRESSIVE)
        out(f"{e:22s}{p:+8.3f}  [{lo:+.3f}, {hi:+.3f}]{'':<6s}{verdict(p, lo, hi, e, ref)}")
    out()

    # ---------------- 3. matched size ----------------
    out("3. MATCHED-SIZE COMPARISONS — corpus with parameter count held ~constant")
    # REGIME-matched pairs first: same size AND same training regime (both
    # pretrain-only), so corpus is the only variable that differs apart from
    # architecture family. These are the cleanest corpus comparisons available
    # and were only possible after the pretrain-only VoxCeleb2 checkpoints were
    # added.
    pairs = [("redimnet_S_vb2_ptn", "redimnet_b3_ptn",
              "REGIME-MATCHED 3.15M vb2/ptn vs 3.23M vox2/ptn"),
             ("redimnet_M_vb2_ptn", "redimnet_b2",
              "REGIME-MATCHED 4.81M vb2/ptn vs 5.07M vox2/ptn"),
             ("redimnet_S_vb2_ptn", "redimnet_b3", "3.15M VoxBlink2 vs 3.23M VoxCeleb2/ft"),
             ("redimnet_S_vb2", "redimnet_b3", "3.15M VoxBlink2+ vs 3.23M VoxCeleb2/ft"),
             ("redimnet_M_vb2", "redimnet_b2", "4.81M VoxBlink2+ vs 5.07M VoxCeleb2/ptn"),
             ("redimnet_S_vb2_ptn", "redimnet_b5_ptn",
              "cross-size check 3.15M vb2/ptn vs 7.66M vox2/ptn")]
    out("-" * 100)
    for a, b, label in pairs:
        if a not in enc or b not in enc:
            continue
        p, lo, hi = paired_diff_ci(rows, a, b, EXPRESSIVE)
        out(f"{label:42s}{p:+8.3f}  [{lo:+.3f}, {hi:+.3f}]   {verdict(p, lo, hi, a, b)}")
    out()

    # ---------------- 4. ptn vs finetuned ----------------
    out("4. PRETRAIN-ONLY vs FINE-TUNED — same architecture, same size, both corpora")
    out("   negative = pretrain-only has the LOWER error")
    out("-" * 100)
    ft_pairs = [
        ("redimnet_M_vb2_ptn", "redimnet_M_vb2", "VoxBlink2  M : ptn vs ft_mix"),
        ("redimnet_S_vb2_ptn", "redimnet_S_vb2", "VoxBlink2  S : ptn vs ft_mix"),
        ("redimnet_b3_ptn", "redimnet_b3", "VoxCeleb2  b3: ptn vs ft_lm"),
        ("redimnet_b5_ptn", "redimnet_b5", "VoxCeleb2  b5: ptn vs ft_lm"),
        ("redimnet_b6", "redimnet_b6_lm", "VoxCeleb2  b6: ptn vs ft_lm"),
    ]
    signs = {"VoxBlink2": [], "VoxCeleb2": []}
    for a, b, label in ft_pairs:
        if a not in enc or b not in enc:
            out(f"{label:42s}  (checkpoint not in panel)")
            continue
        p, lo, hi = paired_diff_ci(rows, a, b, EXPRESSIVE)
        signs[label.split()[0]].append((p, lo, hi, label))
        out(f"{label:42s}{p:+8.3f}  [{lo:+.3f}, {hi:+.3f}]   {verdict(p, lo, hi, a, b)}")
    out()
    for corpus, vals in signs.items():
        if not vals:
            continue
        neg = sum(1 for p, _, _, _ in vals if p < 0)
        est = sum(1 for p, lo, hi, _ in vals if hi < 0 or lo > 0)
        out(f"  {corpus}: pretrain-only lower in {neg}/{len(vals)} pairs, "
            f"{est} established")
    out("  If the direction differs by corpus, the effect is corpus-specific and")
    out("  no general claim about fine-tuning is supported.")
    out()

    # ---------------- 5. campplus, the deployed one ----------------
    out("5. CAMPPLUS — the encoder Chatterbox conditions on")
    out("-" * 100)
    for e in ranked:
        if e == "campplus":
            continue
        p, lo, hi = paired_diff_ci(rows, "campplus", e, EXPRESSIVE)
        out(f"campplus vs {e:22s}{p:+8.3f}  [{lo:+.3f}, {hi:+.3f}]   "
            f"{verdict(p, lo, hi, 'campplus', e)}")
    out()

    # ---------------- 6. per condition ----------------
    out("6. CONDITION BY CONDITION — is the ordering stable?")
    out(f"{'encoder':22s}" + "".join(f"{c[:9]:>10s}" for c in CONDS))
    out("-" * (22 + 10 * len(CONDS)))
    for e in ranked:
        line = f"{e:22s}"
        for c in CONDS:
            bs = by_speaker(rows, e, [c])
            line += f"{eer_of(bs):10.3f}"
        out(line)
    out()
    tops = {}
    for c in EXPRESSIVE:
        vals = {e: eer_of(by_speaker(rows, e, [c])) for e in enc}
        tops[c] = min(vals, key=lambda k: vals[k])
    out("lowest per condition: " + ", ".join(f"{c}={tops[c]}" for c in EXPRESSIVE))
    out()

    # ---------------- 7. per speaker ----------------
    out("7. PER SPEAKER — does the leader hold for every individual?")
    speakers = sorted({r["enroll_speaker"] for r in rows})
    head = [ref, "redimnet_b6_lm", "ecapa", "campplus"]
    head = [h for h in head if h in enc]
    out(f"{'speaker':12s}" + "".join(f"{h[:18]:>20s}" for h in head))
    out("-" * (12 + 20 * len(head)))
    wins = defaultdict(int)
    for s in speakers:
        sub = [r for r in rows if r["enroll_speaker"] == s]
        line = f"{s:12s}"
        vals = {}
        for h in head:
            v = eer_of(by_speaker(sub, h, EXPRESSIVE))
            vals[h] = v
            line += f"{v:20.3f}"
        out(line)
        allv = {e: eer_of(by_speaker(sub, e, EXPRESSIVE)) for e in enc}
        wins[min(allv, key=lambda k: allv[k])] += 1
    out()
    out("lowest EER per speaker, across all 12: " +
        ", ".join(f"{k}x{v}" for k, v in sorted(wins.items(), key=lambda x: -x[1])))
    out(f"({ref} is lowest for {wins.get(ref,0)} of {len(speakers)} speakers)")

    (HERE / "RESULTS_FINAL.md").write_text(
        "# Experiment A — final statistical analysis\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE/'RESULTS_FINAL.md'}")


if __name__ == "__main__":
    main()
