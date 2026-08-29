"""How big is the EER tie-break defect UNDER WEIGHTED DRAWS? Reads only.

Validation V2 compared `integrity_pass.py: eer_w` against the reference
estimator at UNIT weights and found 2.2e-4 on Experiment D's trial subset. That
was the wrong place to look.

The vertex bootstrap does not run at unit weights. It runs at integer speaker
multiplicities drawn from a multinomial, so FRR and FAR take FEWER distinct
values than at unit weights, ties at the minimum |FRR - FAR| are far more
common, and the two tie-break rules diverge further. Every interval in this
project comes from those weighted draws, not from the unit-weight point.

So this measures the disagreement where it actually lives:

  1. on Experiment D's cells, across the same draws analyze_d.py used;
  2. on EXPERIMENT A's frozen scores.csv, across the draws integrity_pass.py
     used (seed 20260828, B = 20,000) — because if the defect is large there,
     published A intervals move and that is a retraction, not a footnote.

Writes TIEBREAK.md. Changes nothing.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

import dcore  # noqa: E402
from build_enroll_d import SPEAKERS, EXPRESSIVE, ARMS  # noqa: E402

B = 20_000
A_SEED = 20260828     # integrity_pass.py
D_SEED = 20260830     # analyze_d.py
FWER = 0.05

dcore.arm_guard()


def main() -> None:
    L: list[str] = []

    def out(s: str = "") -> None:
        print(s, flush=True)
        L.append(s)

    ns, sha = dcore.integrity_funcs()
    Cell, eer_w, pct_ci, boot_p, holm = (ns["Cell"], ns["eer_w"], ns["pct_ci"],
                                         ns["boot_p"], ns["holm"])

    # ================= Experiment A =========================================
    rows = [r for r in csv.DictReader(open(DATA / "scores.csv", encoding="utf-8"))
            if r["analysis"] == "A" and r["condition"] in EXPRESSIVE]
    # RELEASE: the panel is read from the declared registry rather than
    # from a listing of the embedding cache, which is not published.
    # Same fourteen names, and it is how audit_integrity.py selects
    # its score columns.
    import encoders as _E
    encs = sorted({c for c in rows[0]} & set(_E.ALL))
    spk = sorted({r["enroll_speaker"] for r in rows})
    sidx = {s: i for i, s in enumerate(spk)}
    eid = np.array([sidx[r["enroll_speaker"]] for r in rows])
    tid = np.array([sidx[r["test_speaker"]] for r in rows])
    gen = np.array([r["label"] == "genuine" for r in rows])

    a_cells = {}
    for e in encs:
        v = np.array([float(r[e]) for r in rows])
        a_cells[e] = dcore.make_cell(Cell, v, gen, eid, tid)

    rng = np.random.default_rng(A_SEED)
    M = rng.multinomial(len(spk), np.full(len(spk), 1.0 / len(spk)), size=B)
    uniq, inv = np.unique(M, axis=0, return_inverse=True)

    out("=" * 96)
    out("EER TIE-BREAK: how far apart are the two rules UNDER WEIGHTED DRAWS?")
    out("=" * 96)
    out(f"Experiment A: {len(rows):,} trials, {len(encs)} encoders, "
        f"{len(uniq)} distinct draws of {B:,} (seed {A_SEED}).")
    out()

    old = {e: np.array([eer_w(a_cells[e], m, True) for m in uniq]) for e in encs}
    new = {e: np.array([dcore.eer_exact(a_cells[e], m, True) for m in uniq]) for e in encs}

    out("MARGINAL EER per draw — |eer_w − eer_exact|")
    out(f"{'encoder':22s}{'unit wt':>10s}{'mean':>10s}{'p95':>10s}{'max':>10s}"
        f"{'% draws tied':>14s}")
    ones = np.ones(len(spk), dtype=np.int64)
    worst_unit = 0.0
    worst_w = 0.0
    for e in encs:
        d = np.abs(old[e] - new[e])
        u = abs(eer_w(a_cells[e], ones, True) - dcore.eer_exact(a_cells[e], ones, True))
        worst_unit = max(worst_unit, u)
        worst_w = max(worst_w, d.max())
        out(f"{e:22s}{u:10.2e}{d.mean():10.4f}{np.percentile(d, 95):10.4f}"
            f"{d.max():10.4f}{100*np.mean(d > 0):13.1f}%")
    out()
    out(f"   worst at UNIT weights   : {worst_unit:.2e}")
    out(f"   worst under WEIGHTED draws: {worst_w:.4f}   "
        f"<-- {worst_w/max(worst_unit,1e-12):.0f}x larger" if worst_unit else "")
    out()

    # --- does any Experiment A conclusion move? ---------------------------
    pairs = [(encs[i], encs[j]) for i in range(len(encs)) for j in range(i + 1, len(encs))]
    res = {}
    for tag, boo in (("eer_w", old), ("eer_exact", new)):
        ps, dirs = [], []
        for a, b in pairs:
            d = (boo[a] - boo[b])[inv]
            ps.append(boot_p(d))
            lo, hi = pct_ci(d, 0.05)
            dirs.append((lo, hi))
        rej = holm(ps, FWER)
        res[tag] = (ps, rej, dirs)
    n_old = sum(res["eer_w"][1])
    n_new = sum(res["eer_exact"][1])
    flips = [pairs[i] for i in range(len(pairs))
             if res["eer_w"][1][i] != res["eer_exact"][1][i]]

    out("DOES ANY PUBLISHED EXPERIMENT A CONCLUSION MOVE?")
    out(f"   confirmatory family = all {len(pairs)} pairwise comparisons, Holm at {FWER}")
    out(f"   survivors under eer_w (as published) : {n_old}")
    out(f"   survivors under eer_exact            : {n_new}")
    out(f"   decisions that change                : {len(flips)}")
    for a, b in flips:
        i = pairs.index((a, b))
        out(f"      {a} vs {b}: p {res['eer_w'][0][i]:.5f} -> "
            f"{res['eer_exact'][0][i]:.5f}, "
            f"{'LOST' if res['eer_w'][1][i] else 'GAINED'}")
    out()

    # CAMPPlus, the most robust A finding: 13 of 13
    cp = [(i, p) for i, p in enumerate(pairs) if "campplus" in p]
    cp_old = sum(res["eer_w"][1][i] for i, _ in cp)
    cp_new = sum(res["eer_exact"][1][i] for i, _ in cp)
    out(f"   CAMPPlus highest-error claim: {cp_old}/13 under eer_w, "
        f"{cp_new}/13 under eer_exact")
    out()

    # ================= Experiment D =========================================
    drows = list(csv.DictReader(open(DATA / "scores_d.csv", encoding="utf-8")))
    dsid = {s: i for i, s in enumerate(SPEAKERS)}
    deid = np.array([dsid[r["enroll_speaker"]] for r in drows])
    dtid = np.array([dsid[r["test_speaker"]] for r in drows])
    dgen = np.array([r["label"] == "genuine" for r in drows])
    dcond = np.array([r["condition"] for r in drows])
    dsel = np.isin(dcond, EXPRESSIVE)
    duniq, dinv = dcore.unique_draws(B, len(SPEAKERS), D_SEED)

    out(f"Experiment D: {int(dsel.sum()):,} expressive trials, {len(duniq)} distinct "
        f"draws (seed {D_SEED}).")
    out(f"{'arm':16s}{'encoder':22s}{'unit wt':>10s}{'mean':>10s}{'p95':>10s}{'max':>10s}")
    dworst_u = dworst_w = 0.0
    o8 = np.ones(len(SPEAKERS), dtype=np.int64)
    for arm in ("neutral", "mixed6"):
        for e in encs:
            v = np.array([float(r[f"{arm}::{e}"]) for r in drows])
            c = dcore.make_cell(Cell, v[dsel], dgen[dsel], deid[dsel], dtid[dsel])
            o = np.array([eer_w(c, m, True) for m in duniq])
            n = np.array([dcore.eer_exact(c, m, True) for m in duniq])
            d = np.abs(o - n)
            u = abs(eer_w(c, o8, True) - dcore.eer_exact(c, o8, True))
            dworst_u, dworst_w = max(dworst_u, u), max(dworst_w, d.max())
            out(f"{arm:16s}{e:22s}{u:10.2e}{d.mean():10.4f}"
                f"{np.percentile(d, 95):10.4f}{d.max():10.4f}")
    out()
    out(f"   D worst at unit weights    : {dworst_u:.2e}")
    out(f"   D worst under weighted draws: {dworst_w:.4f}")
    out()

    # --- would the defect have changed any Experiment D conclusion? ---------
    # D already used eer_exact. This asks the counterfactual: had it used eer_w,
    # would F1 have come out differently?
    dres = {}
    for tag, fn in (("eer_w", eer_w), ("eer_exact", dcore.eer_exact)):
        ps, sgn = [], []
        for e in encs:
            bb = {}
            for arm in ("neutral", "mixed6"):
                v = np.array([float(r[f"{arm}::{e}"]) for r in drows])
                c = dcore.make_cell(Cell, v[dsel], dgen[dsel], deid[dsel], dtid[dsel])
                bb[arm] = np.array([fn(c, m, True) for m in duniq])[dinv]
            d = bb["mixed6"] - bb["neutral"]
            ps.append(boot_p(d))
            sgn.append(np.median(d) < 0)
        dres[tag] = (ps, holm(ps, FWER), sgn)
    n_d_old = sum(1 for r, s in zip(*dres["eer_w"][1:]) if r and s)
    n_d_new = sum(1 for r, s in zip(*dres["eer_exact"][1:]) if r and s)
    out("WOULD THE DEFECT HAVE CHANGED EXPERIMENT D's F1 CALL?")
    out(f"   encoders improving under Holm, eer_w    : {n_d_old}/14")
    out(f"   encoders improving under Holm, eer_exact: {n_d_new}/14  (what D reports)")
    out()

    L.append("")
    (HERE / "tiebreak_check.log").write_text("\n".join(L), encoding="utf-8")

    (HERE / "tiebreak_check.log").write_text("\n".join(L), encoding="utf-8")

    md = ["# EER TIE-BREAK — measured under weighted draws", "",
          "`validate_d.py` V2 compared the two tie-break rules at **unit weights** and "
          f"reported {worst_unit:.1e} on Experiment A and {dworst_u:.1e} on Experiment D. "
          "**That was the wrong place to look, and it understated the defect.**", "",
          "The vertex bootstrap never runs at unit weights. It runs at integer speaker "
          "multiplicities, so FRR and FAR take fewer distinct values, ties at the minimum "
          "|FRR − FAR| are far more common, and the two rules diverge further. Every "
          "interval in this project comes from those draws.", "",
          "| where | at unit weights | under weighted draws (max) |", "|---|---:|---:|",
          f"| Experiment A, {len(rows):,} trials | {worst_unit:.1e} | **{worst_w:.4f}** |",
          f"| Experiment D, {int(dsel.sum()):,} trials | {dworst_u:.1e} | **{dworst_w:.4f}** |",
          "", f"So the honest figure is **{max(worst_w, dworst_w):.3f}**, not "
              f"{max(worst_unit, dworst_u):.1e} — the same order as the null band "
              "(0.007–0.037) and a fifth of the smallest effect Experiment D claims "
              "(0.025). It is not a rounding difference.", "",
          "## Does any published Experiment A conclusion move?", "",
          f"The confirmatory family is all {len(pairs)} pairwise encoder comparisons, "
          f"Holm at family-wise α = {FWER}, on the frozen `scores.csv` and the draws "
          f"`integrity_pass.py` used (seed {A_SEED}, B = {B:,}).", "",
          "| | survivors of 91 |", "|---|---:|",
          f"| `eer_w` — as published in `INTEGRITY_PASS.md` | **{n_old}** |",
          f"| `eer_exact` — corrected tie-break | **{n_new}** |",
          f"| decisions that change | **{len(flips)}** |", ""]
    if flips:
        md += ["Changed decisions:", ""]
        for a, b in flips:
            i = pairs.index((a, b))
            md.append(f"- `{a}` vs `{b}`: p {res['eer_w'][0][i]:.5f} → "
                      f"{res['eer_exact'][0][i]:.5f}, "
                      f"**{'LOST' if res['eer_w'][1][i] else 'GAINED'}**")
        md.append("")
    md += ["## Would the defect have changed Experiment D?", "",
           "Experiment D already uses the corrected rule. This is the counterfactual: "
           "had it used `eer_w`, would F1 have come out differently?", "",
           "| estimator | encoders improving under Holm |", "|---|---:|",
           f"| `eer_w` | {n_d_old} of 14 |",
           f"| `eer_exact` (what D reports) | {n_d_new} of 14 |", "",
           f"The most robust finding in Experiment A — CAMPPlus has the highest error of "
           f"the fourteen, surviving all 13 of its comparisons — stands at **{cp_old}/13** "
           f"under the published estimator and **{cp_new}/13** under the corrected one.", ""]
    (HERE / "TIEBREAK.md").write_text("\n".join(md), encoding="utf-8")
    out("[written] TIEBREAK.md, tiebreak_check.log")


if __name__ == "__main__":
    main()
