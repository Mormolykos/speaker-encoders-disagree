"""FINAL STATISTICAL INTEGRITY PASS. Reads scores.csv only.

Adds no data, runs no model, touches no audio, changes no trial definition.
Everything here is a re-analysis of the frozen 11,935-trial manifest.

WHY THIS FILE EXISTS
--------------------
`AUDIT.md` recorded three defects in the analysis that produced `RESULTS_FINAL.md`.
This script fixes all three and measures how much each one mattered.

  1. RESAMPLING UNIT WAS WRONG.
     `analyze_final.py: paired_diff_ci` resamples ENROLL speakers. But
     `audit_integrity.log` item 7 shows each of the 8 speakers also appears as an
     impostor under the 7 *other* enroll speakers. So dropping a speaker from a
     resample removed them as an enrollee and left them in as an impostor. The
     independent unit is the SPEAKER, who sits on both sides of the design.

     The trial list is a directed graph on 8 speakers: genuine trials are the
     self-loops, impostor trials are the 56 ordered edges. The correct resample
     for such data is the VERTEX bootstrap (Snijders & Borgatti 1999): draw the
     8 vertices with replacement, then take the induced sub-multigraph. If
     speaker s is drawn m_s times, their genuine trials enter with weight m_s and
     the impostor edge (e -> t) enters with weight m_e * m_t. A speaker not drawn
     contributes NOTHING on either side, which is the property the old scheme
     lacked.

     Both schemes are run here on the IDENTICAL draws, so any difference in
     interval width is the scheme and not bootstrap noise.

  2. NO MULTIPLE-COMPARISON CORRECTION. ~49 intervals at alpha=0.05.
     Handled by declaring families up front and applying Holm-Bonferroni inside
     each, at family-wise alpha 0.05.

  3. WINNER'S CURSE. `redimnet_M_vb2_ptn` was selected as the lowest observed
     error and then tested against all 13 others. Handled two ways: the argmin is
     re-selected inside every bootstrap draw to get a selection frequency, and
     the set of encoders not distinguishable from the observed leader under the
     corrected, corrected-for-multiplicity test is reported.

WEIGHTED EER
------------
Weights avoid materialising repeats. Because trial VALUES never change across
draws — only their weights do — the sort and the threshold grid are computed
once per encoder and reused, which is what makes 20,000 draws over 14 encoders
and two schemes cheap. Verified against spkproof's reference at unit weights.
"""
from __future__ import annotations

import csv
import ctypes
import os
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))
sys.path.insert(0, r"<HOME>\Desktop\spkproof\src")

import encoders as E  # noqa: E402
from spkproof.panel import equal_error_rate as _eer_reference  # noqa: E402


# --------------------------------------------------------------------------
# memory guard — standing rule for every script in this directory
# --------------------------------------------------------------------------
class _MEMSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def _guard(floor_gb: float = 6.0) -> None:
    st = _MEMSTATUSEX()
    st.dwLength = ctypes.sizeof(_MEMSTATUSEX)
    while True:
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
        if st.ullAvailPhys / 2 ** 30 < floor_gb:
            print(f"[guard] {st.ullAvailPhys / 2**30:.2f} GB free — aborting",
                  flush=True)
            os._exit(97)
        time.sleep(2)


threading.Thread(target=_guard, daemon=True).start()

B = 20_000
SEED = 20260828
FWER = 0.05
CONDS = ["NeutralHeldout", "Happy", "Angry", "Scared", "Whisper", "Shouting"]
EXPRESSIVE = [c for c in CONDS if c != "NeutralHeldout"]


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------
class Cell:
    """One encoder's scores, pre-sorted with a fixed threshold grid."""
    __slots__ = ("gg", "ie", "it", "kg", "ki", "n_gen", "n_imp")


def build():
    rows = [r for r in csv.DictReader(open(DATA / "scores.csv", encoding="utf-8"))
            if r["analysis"] == "A" and r["condition"] in EXPRESSIVE]
    enc = [e for e in E.ALL if e in rows[0]]
    spk = sorted({r["enroll_speaker"] for r in rows})
    sidx = {s: i for i, s in enumerate(spk)}

    cells: dict[str, Cell] = {}
    raw: dict[str, tuple[list[float], list[float]]] = {}
    for e in enc:
        gv, gg, iv, ie, it = [], [], [], [], []
        for r in rows:
            v = float(r[e])
            a, t = sidx[r["enroll_speaker"]], sidx[r["test_speaker"]]
            if r["label"] == "genuine":
                gv.append(v)
                gg.append(a)
            else:
                iv.append(v)
                ie.append(a)
                it.append(t)
        gv_a, gg_a = np.asarray(gv), np.asarray(gg)
        iv_a, ie_a, it_a = np.asarray(iv), np.asarray(ie), np.asarray(it)
        og, oi = np.argsort(gv_a, kind="stable"), np.argsort(iv_a, kind="stable")
        gvs, ivs = gv_a[og], iv_a[oi]
        thr = np.unique(np.concatenate([gv_a, iv_a]))

        c = Cell()
        c.gg = gg_a[og]
        c.ie, c.it = ie_a[oi], it_a[oi]
        c.kg = np.searchsorted(gvs, thr, side="left")
        c.ki = np.searchsorted(ivs, thr, side="left")
        c.n_gen, c.n_imp = gv_a.size, iv_a.size
        cells[e] = c
        raw[e] = (gv, iv)
    return enc, spk, cells, raw


def eer_w(c: Cell, m: np.ndarray, dyadic: bool) -> float:
    """EER with per-trial weights induced by a speaker resample.

    dyadic=True  -> impostor edge (e,t) weighted m_e * m_t  (correct scheme)
    dyadic=False -> impostor edge (e,t) weighted m_e        (old scheme)
    """
    wg = m[c.gg].astype(np.float64)
    cg = np.concatenate(([0.0], np.cumsum(wg)))
    wgt = cg[-1]
    wi = (m[c.ie] * m[c.it] if dyadic else m[c.ie]).astype(np.float64)
    ci = np.concatenate(([0.0], np.cumsum(wi)))
    wit = ci[-1]
    if wgt == 0 or wit == 0:
        return float("nan")
    frr = cg[c.kg] / wgt
    far = (wit - ci[c.ki]) / wit
    # PLATEAU TIE-BREAK, corrected 2026-08-29 to match spkproof.
    # `np.argmin` returns the FIRST minimiser, which is the LOWER threshold —
    # not the better operating point. An EER is the balanced point a system
    # would actually run at, so when two thresholds tie on |FRR - FAR| the
    # correct one is the one with the smaller EER. On genuine [0.4, 0.6] against
    # impostor [0.5, 0.5] the two rules return 0.25 and 0.75 for the same data.
    #
    # Ties are rare at unit weights and COMMON under integer speaker
    # multiplicities, which is the only regime this function is ever called in:
    # measured 0.0 at unit weights but 6.3e-3 under weighted draws, on 1.2-2.2%
    # of them. That is the same order as the null band. It changed no decision
    # in Experiment A (28/91 survivors either way) or D (14/14), which is why
    # this is a correctness fix and not a retraction.
    gap = np.abs(frr - far)
    lo = gap.min()
    tied = np.flatnonzero(gap <= lo + 1e-15)
    eer = 0.5 * (frr[tied] + far[tied])
    return float(eer.min())


# --------------------------------------------------------------------------
# inference helpers
# --------------------------------------------------------------------------
def pct_ci(d: np.ndarray, alpha: float) -> tuple[float, float]:
    d = np.sort(d[~np.isnan(d)])
    lo = d[int(len(d) * (alpha / 2))]
    hi = d[min(len(d) - 1, int(len(d) * (1 - alpha / 2)))]
    return float(lo), float(hi)


def boot_p(d: np.ndarray) -> float:
    """Two-sided bootstrap p by CI inversion, with the standard +1 smoothing."""
    d = d[~np.isnan(d)]
    n = d.size
    lo = (1 + np.sum(d >= 0)) / (n + 1)
    hi = (1 + np.sum(d <= 0)) / (n + 1)
    return float(min(1.0, 2 * min(lo, hi)))


def holm(pvals: list[float], alpha: float = FWER) -> list[bool]:
    """Holm-Bonferroni step-down. Returns reject flags in input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [False] * m
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (m - rank):
            out[i] = True
        else:
            break
    return out


def spearman(x, y) -> float:
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[o[k]] = avg
            i = j + 1
        return r
    a, b = np.array(rank(list(x))), np.array(rank(list(y)))
    a, b = a - a.mean(), b - b.mean()
    return float((a @ b) / np.sqrt((a @ a) * (b @ b)))


# --------------------------------------------------------------------------
def main() -> None:
    L: list[str] = []

    def out(s: str = "") -> None:
        print(s, flush=True)
        L.append(s)

    enc, spk, cells, raw = build()
    n_spk = len(spk)
    ones = np.ones(n_spk, dtype=np.int64)

    out("=" * 100)
    out("FINAL STATISTICAL INTEGRITY PASS")
    out(f"{len(enc)} encoders, {n_spk} speakers, expressive conditions only, "
        f"B={B:,} draws, family-wise alpha={FWER}")
    out("No new data. scores.csv and the frozen trial manifest are unchanged.")
    out("=" * 100)
    out()

    # ---- 0. the weighted estimator must reproduce the reference -----------
    out("0. ESTIMATOR SELF-CHECK — weighted EER at unit weights vs spkproof")
    worst = 0.0
    for e in enc:
        a = eer_w(cells[e], ones, dyadic=True)
        b = eer_w(cells[e], ones, dyadic=False)
        ref = _eer_reference(*raw[e])
        worst = max(worst, abs(a - ref), abs(b - ref))
    out(f"   max |weighted - reference| over {len(enc)} encoders: {worst:.2e}")
    if worst > 1e-9:
        raise AssertionError("weighted EER disagrees with the reference")
    out("   PASS — the two schemes are identical at unit weights, as they must be.")
    out()

    point = {e: eer_w(cells[e], ones, dyadic=True) for e in enc}
    ranked = sorted(enc, key=lambda e: point[e])
    leader = ranked[0]

    # ---- 1. run both schemes on identical draws ---------------------------
    rng = np.random.default_rng(SEED)
    M = rng.multinomial(n_spk, np.full(n_spk, 1.0 / n_spk), size=B)
    boot = {"dyadic": np.empty((B, len(enc))), "enroll": np.empty((B, len(enc)))}
    t0 = time.time()
    for b in range(B):
        m = M[b]
        for j, e in enumerate(enc):
            c = cells[e]
            boot["dyadic"][b, j] = eer_w(c, m, True)
            boot["enroll"][b, j] = eer_w(c, m, False)
        if b and b % 4000 == 0:
            out(f"   [{b:,}/{B:,}  {time.time()-t0:.0f}s]")
    out(f"   bootstrap done in {time.time()-t0:.0f}s")
    out()
    col = {e: j for j, e in enumerate(enc)}

    # ---- 2. item 1: did the resampling unit matter? -----------------------
    out("=" * 100)
    out("ITEM 1 — THE RESAMPLING UNIT. Old scheme (resample ENROLL speakers)")
    out("versus corrected scheme (resample SPEAKERS, rebuild BOTH sides).")
    out("Identical draws, so the only difference is the scheme.")
    out("=" * 100)
    out(f"{'encoder':22s}{'EER':>7s}  {'OLD 95% CI':<20s}{'CORRECTED 95% CI':<20s}"
        f"{'width':>7s}{'width':>8s}{'ratio':>8s}")
    out(f"{'':22s}{'':>7s}  {'(enroll only)':<20s}{'(speaker, dyadic)':<20s}"
        f"{'old':>7s}{'new':>8s}{'new/old':>8s}")
    out("-" * 100)
    ratios = []
    for e in ranked:
        lo_o, hi_o = pct_ci(boot["enroll"][:, col[e]], 0.05)
        lo_n, hi_n = pct_ci(boot["dyadic"][:, col[e]], 0.05)
        wo, wn = hi_o - lo_o, hi_n - lo_n
        ratios.append(wn / wo)
        out(f"{e:22s}{point[e]:7.3f}  [{lo_o:.3f}, {hi_o:.3f}]{'':<7s}"
            f"[{lo_n:.3f}, {hi_n:.3f}]{'':<7s}{wo:7.3f}{wn:8.3f}{wn/wo:8.2f}")
    out()
    out(f"   marginal interval width ratio (corrected / old): "
        f"median {np.median(ratios):.2f}, min {min(ratios):.2f}, max {max(ratios):.2f}")
    out()

    # Same question on the DIFFERENCES, which is what every claim rests on.
    # Both schemes at the SAME draw count, so a call that changes here changed
    # because of the resampling unit and not because B went from 3,000 to 20,000.
    out("   The claims rest on DIFFERENCES, not marginals. Same draws, both")
    out("   schemes, so any changed call below is the resampling unit alone:")
    out(f"{'vs the leader':22s}{'dEER':>8s}  {'OLD 95% CI':<20s}{'CORRECTED 95% CI':<20s}"
        f"{'call change':<28s}")
    out("-" * 100)
    dr = []
    for e in ranked[1:]:
        da = boot["enroll"][:, col[e]] - boot["enroll"][:, col[leader]]
        db = boot["dyadic"][:, col[e]] - boot["dyadic"][:, col[leader]]
        lo_o, hi_o = pct_ci(da, 0.05)
        lo_n, hi_n = pct_ci(db, 0.05)
        dr.append((hi_n - lo_n) / (hi_o - lo_o))
        exc_o = lo_o > 0 or hi_o < 0
        exc_n = lo_n > 0 or hi_n < 0
        ch = ("unchanged" if exc_o == exc_n else
              "LOST (was established)" if exc_o else "GAINED")
        out(f"{e:22s}{point[e]-point[leader]:+8.3f}  [{lo_o:+.3f}, {hi_o:+.3f}]"
            f"{'':<6s}[{lo_n:+.3f}, {hi_n:+.3f}]{'':<6s}{ch:<28s}")
    out()
    out(f"   paired-difference interval width ratio (corrected / old): "
        f"median {np.median(dr):.2f}, min {min(dr):.2f}, max {max(dr):.2f}")
    out()

    # ---- 3. item 2+3: families, Holm, and the leader ----------------------
    out("=" * 100)
    out("ITEM 2 — MULTIPLE COMPARISONS. Families declared before testing.")
    out("=" * 100)
    out("  CONFIRMATORY (H1, PROTOCOL_A section 3: encoders differ materially")
    out(f"  under expressive phonation) = ALL {len(enc)*(len(enc)-1)//2} pairwise")
    out("  encoder comparisons. Reporting a subset of a pairwise family and")
    out("  correcting only that subset would understate the multiplicity, so the")
    out("  whole family is tested.")
    out("  EXPLORATORY E1 (corpus at matched size/regime) = 6 comparisons.")
    out("  EXPLORATORY E2 (pretrain-only vs fine-tuned)  = 5 comparisons.")
    out("  The 14 marginal intervals are descriptive and carry no claim.")
    out()

    pairs = [(enc[i], enc[j]) for i in range(len(enc)) for j in range(i + 1, len(enc))]
    dstats = {}
    for a, b in pairs:
        d = boot["dyadic"][:, col[a]] - boot["dyadic"][:, col[b]]
        dstats[(a, b)] = (point[a] - point[b], d, boot_p(d))
    ps = [dstats[k][2] for k in pairs]
    rej = holm(ps, FWER)
    surv = {k: r for k, r in zip(pairs, rej)}
    m_fam = len(pairs)
    out(f"CONFIRMATORY FAMILY: {sum(rej)} of {m_fam} pairwise comparisons survive")
    out(f"Holm-Bonferroni at family-wise alpha {FWER}. Under the corrected")
    out(f"resampling scheme. Uncorrected, {sum(1 for k in pairs if pct_ci(dstats[k][1],0.05)[0] > 0 or pct_ci(dstats[k][1],0.05)[1] < 0)} would be called established.")
    out()

    out("=" * 100)
    out(f"ITEM 3 — WINNER'S CURSE. Observed leader: {leader} ({point[leader]:.3f})")
    out("=" * 100)
    sel = np.argmin(boot["dyadic"], axis=1)
    freq = np.bincount(sel, minlength=len(enc)) / B
    out("   How often is each encoder the argmin when the selection is REDONE")
    out("   inside every bootstrap draw? (this is the selection procedure's own")
    out("   sampling distribution, which is what a post-hoc winner needs)")
    for j in np.argsort(-freq):
        if freq[j] > 0.001:
            out(f"      {enc[j]:22s}{freq[j]*100:6.1f}%")
    out(f"   The observed leader is selected in {freq[col[leader]]*100:.1f}% of draws.")
    out()
    out(f"   Comparisons against {leader}, corrected resampling, Holm within the")
    out(f"   {m_fam}-comparison confirmatory family:")
    out(f"{'encoder':22s}{'dEER':>8s}  {'95% CI (uncorr.)':<22s}"
        f"{'p':>9s}  {'Holm@0.05':<12s}")
    out("-" * 100)
    indist = [leader]
    for e in ranked[1:]:
        k = (leader, e) if (leader, e) in dstats else (e, leader)
        pt, d, p = dstats[k]
        if k[0] != e:  # stored as leader - e; flip so positive = e worse
            pt, d = -pt, -d
        lo, hi = pct_ci(d, 0.05)
        ok = surv[k]
        if not ok:
            indist.append(e)
        out(f"{e:22s}{pt:+8.3f}  [{lo:+.3f}, {hi:+.3f}]{'':<4s}{p:9.4f}  "
            f"{'SURVIVES' if ok else 'does not survive':<12s}")
    out()
    out(f"   NOT DISTINGUISHABLE from the observed leader after correction: "
        f"{len(indist)} encoders")
    out("      " + ", ".join(indist))
    out()

    # ---- 4. item 5: campplus ---------------------------------------------
    out("=" * 100)
    out("ITEM 5 — CAMPPLUS. Same family, same correction.")
    out("=" * 100)
    cp_ok = 0
    for e in ranked:
        if e == "campplus":
            continue
        k = ("campplus", e) if ("campplus", e) in dstats else (e, "campplus")
        pt, d, p = dstats[k]
        if k[0] != "campplus":
            pt, d = -pt, -d
        lo, hi = pct_ci(d, 0.05)
        ok = surv[k]
        cp_ok += ok
        out(f"campplus vs {e:22s}{pt:+8.3f}  [{lo:+.3f}, {hi:+.3f}]  p={p:.4f}  "
            f"{'SURVIVES' if ok else 'does not survive'}")
    out(f"   {cp_ok} of {len(enc)-1} CAMPPlus comparisons survive Holm correction.")
    out()

    # ---- 5. item 4: exploratory corpus family ----------------------------
    out("=" * 100)
    out("ITEM 4 — CORPUS COMPARISONS. Exploratory family E1, corrected resampling,")
    out("Holm within E1. Architecture is FULLY confounded with corpus: every")
    out("VoxBlink2 checkpoint is M/S, every VoxCeleb2 one is b-series. No released")
    out("checkpoint crosses them, so none of these separates data from architecture.")
    out("=" * 100)
    e1 = [("redimnet_S_vb2_ptn", "redimnet_b3_ptn",
           "REGIME-MATCHED 3.15M vb2/ptn vs 3.23M vox2/ptn"),
          ("redimnet_M_vb2_ptn", "redimnet_b2",
           "REGIME-MATCHED 4.81M vb2/ptn vs 5.07M vox2/ptn"),
          ("redimnet_S_vb2_ptn", "redimnet_b3", "3.15M vb2/ptn vs 3.23M vox2/ft"),
          ("redimnet_S_vb2", "redimnet_b3", "3.15M vb2+ vs 3.23M vox2/ft"),
          ("redimnet_M_vb2", "redimnet_b2", "4.81M vb2+ vs 5.07M vox2/ptn"),
          ("redimnet_S_vb2_ptn", "redimnet_b5_ptn",
           "cross-size 3.15M vb2/ptn vs 7.66M vox2/ptn")]

    def family(items, alpha=FWER):
        res = []
        for a, b, lab in items:
            d = boot["dyadic"][:, col[a]] - boot["dyadic"][:, col[b]]
            o = boot["enroll"][:, col[a]] - boot["enroll"][:, col[b]]
            res.append((lab, point[a] - point[b], d, boot_p(d), o))
        flags = holm([r[3] for r in res], alpha)
        m = len(res)
        for (lab, pt, d, p, o), ok in zip(res, flags):
            lo, hi = pct_ci(d, 0.05)
            olo, ohi = pct_ci(o, 0.05)
            blo, bhi = pct_ci(d, alpha / m)          # Bonferroni-level interval
            out(f"{lab:46s}{pt:+7.3f}  old [{olo:+.3f}, {ohi:+.3f}]  "
                f"corr [{lo:+.3f}, {hi:+.3f}]  "
                f"Bonf [{blo:+.3f}, {bhi:+.3f}]  p={p:.4f}  "
                f"{'SURVIVES' if ok else 'does not survive'}")
        return sum(flags), m

    out("-" * 100)
    k1, m1 = family(e1)
    out(f"   {k1} of {m1} survive Holm at family-wise {FWER}.")
    out()

    out("=" * 100)
    out("ITEM (fine-tuning) — Exploratory family E2. negative = pretrain-only lower.")
    out("=" * 100)
    e2 = [("redimnet_M_vb2_ptn", "redimnet_M_vb2", "VoxBlink2 M : ptn vs ft_mix"),
          ("redimnet_S_vb2_ptn", "redimnet_S_vb2", "VoxBlink2 S : ptn vs ft_mix"),
          ("redimnet_b3_ptn", "redimnet_b3", "VoxCeleb2 b3: ptn vs ft_lm"),
          ("redimnet_b5_ptn", "redimnet_b5", "VoxCeleb2 b5: ptn vs ft_lm"),
          ("redimnet_b6", "redimnet_b6_lm", "VoxCeleb2 b6: ptn vs ft_lm")]
    out("-" * 100)
    k2, m2 = family(e2)
    out(f"   {k2} of {m2} survive Holm at family-wise {FWER}.")
    out()

    # ---- 6. item 6: descriptive ordering ---------------------------------
    out("=" * 100)
    out("ITEM 6 — DOES PARAMETER COUNT ORDER THE PANEL? Descriptive only.")
    out("=" * 100)
    pm = [E.REGISTRY[e]["params_m"] for e in enc]
    ee = [point[e] for e in enc]
    rho = spearman(pm, ee)
    out(f"   Spearman rho(params, expressive EER) over {len(enc)} encoders = {rho:+.3f}")
    out("   (a positive rho would mean MORE parameters go with HIGHER error; a")
    out("    strong negative rho would mean size predicts robustness)")
    ranks = {e: i + 1 for i, e in enumerate(ranked)}
    for e in sorted(enc, key=lambda x: -E.REGISTRY[x]["params_m"])[:4]:
        out(f"      {e:22s}{E.REGISTRY[e]['params_m']:6.2f} M   rank "
            f"{ranks[e]}/{len(enc)}")
    for e in sorted(enc, key=lambda x: E.REGISTRY[x]["params_m"])[:3]:
        out(f"      {e:22s}{E.REGISTRY[e]['params_m']:6.2f} M   rank "
            f"{ranks[e]}/{len(enc)}")
    out()

    # ---- 7. leave-one-speaker-out ----------------------------------------
    out("=" * 100)
    out("SENSITIVITY — LEAVE ONE SPEAKER OUT (both sides), corrected scheme.")
    out("With 8 speakers, one individual could carry a pooled result.")
    out("=" * 100)
    out(f"{'dropped':12s}{'leader':24s}{'its EER':>9s}{'  E1 pair 1':>13s}"
        f"{'  E1 pair 2':>13s}")
    out("-" * 100)
    for i, s in enumerate(spk):
        m = ones.copy()
        m[i] = 0
        v = {e: eer_w(cells[e], m, True) for e in enc}
        ld = min(v, key=lambda k: v[k])
        d1 = v["redimnet_S_vb2_ptn"] - v["redimnet_b3_ptn"]
        d2 = v["redimnet_M_vb2_ptn"] - v["redimnet_b2"]
        out(f"{s:12s}{ld:24s}{v[ld]:9.3f}{d1:13.3f}{d2:13.3f}")
    out()
    out("   both E1 regime-matched deltas must stay negative for the corpus")
    out("   association to survive dropping any single speaker.")
    out()

    (HERE / "INTEGRITY_RUN.md").write_text(
        "# Final statistical integrity pass — raw run\n\n```\n"
        + "\n".join(L) + "\n```\n", encoding="utf-8")
    print(f"\n[written] {HERE / 'INTEGRITY_RUN.md'}")


if __name__ == "__main__":
    main()
