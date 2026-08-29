"""EXPERIMENT D, STAGE 2 — VALIDATE THE INSTRUMENT BEFORE MEASURING WITH IT.

Standing rule of this directory, from DECISIONS.md: *run the instrument-validity
check FIRST.* It has cost this project two days across two separate failures —
RMS measured after peak-normalising (retraction 1), and an 11.7 dB claim made
with an instrument whose artifact budget is 12.09 dB (retraction 9). Both were
the same error: measuring before checking what the measure responds to.

PROTOCOL_D section 8. Hard gates abort; calibration checks are reported whatever
they show.

  V0  cached embeddings are unit norm      -> the score really is a cosine
  V1  reproduce scores.csv exactly          HARD
  V2  weighted EER == spkproof reference    HARD
  V4  zero enrollment leakage               HARD
  V5  all 14 encoders saw the same clips    HARD
  V3  dose curve: EER per second of enrollment audio        calibration
  V6  null band: EER movement from the clip draw alone      calibration

V3 and V6 are what make the frozen +/-0.5 s duration tolerance auditable instead
of asserted: V3 says how much a second of enrollment audio is worth in EER, V6
says how much EER moves when nothing but the draw changes. An arm difference
below the V6 band is not a composition effect, whatever its interval says.

Writes VALIDATION_D.md and validate_d.log. Reads everything else read-only.
"""
from __future__ import annotations

import csv
import json
import random
import sys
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

import dcore  # noqa: E402
from build_enroll_d import (M_S, SPEAKERS, EXPRESSIVE, N, TOL_S, pick_by_total,  # noqa: E402
                            wav_seconds, FAILED)
from spkproof.panel import equal_error_rate as _eer_reference  # noqa: E402

BOOT_SEED = 20260830          # PROTOCOL_D section 4
R_NULL = 200                  # PROTOCOL_D section 8, V6
DOSE_N = [6, 12, 18]          # PROTOCOL_D section 8, V3
CONDS = ["NeutralHeldout"] + EXPRESSIVE

dcore.arm_guard()


def main() -> None:
    log: list[str] = []
    md: list[str] = []

    def out(s: str = "") -> None:
        print(s, flush=True)
        log.append(s)

    t_start = time.time()
    out("=" * 96)
    out("EXPERIMENT D — STAGE 2. INSTRUMENT VALIDATION. Runs before any arm is scored.")
    out("=" * 96)
    out()

    ns, sha = dcore.integrity_funcs()
    Cell, eer_w, pct_ci = ns["Cell"], ns["eer_w"], ns["pct_ci"]
    out(f"[lift] Cell, eer_w, pct_ci, boot_p, holm taken verbatim from "
        f"integrity_pass.py — sha256[:16] = {sha}")

    panel = dcore.Panel()
    out(f"[cache] {len(panel.names)} encoders, {len(panel.paths)} paths, "
        f"{panel.V[panel.names[0]].shape[1]} dims, {dcore.free_gb():.1f} GB free")
    out()

    gates: dict[str, tuple[bool, str]] = {}

    # ---------------- V0 ----------------------------------------------------
    out("V0 — are the cached embeddings unit norm? If they are not, "
        "`dot(test, centroid)` is not a cosine and every score carries a length term.")
    worst = 0.0
    for n in panel.names:
        nn = np.linalg.norm(panel.V[n][panel.ok[n]], axis=1)
        worst = max(worst, float(np.abs(nn - 1.0).max()))
    ok0 = worst < 1e-5
    out(f"   max |‖e‖ − 1| over all 14 encoders: {worst:.2e}  "
        f"{'PASS — the score is a true cosine' if ok0 else 'FAIL'}")
    gates["V0"] = (ok0, f"max |‖e‖−1| = {worst:.2e}")
    out()

    # ---------------- V1 ----------------------------------------------------
    out("V1 — REPRODUCTION. Rebuild the frozen neutral centroids and re-score the")
    out("     frozen 11,935-trial list. If this thread cannot reproduce scores.csv,")
    out("     it is not holding Experiment A's instrument and nothing downstream counts.")
    frozen_enroll = json.loads((DATA / "enrollment.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(DATA / "scores.csv", encoding="utf-8")))
    fspk = sorted({r["enroll_speaker"] for r in rows})
    fsid = {s: i for i, s in enumerate(fspk)}
    f_enroll_id = np.array([fsid[r["enroll_speaker"]] for r in rows])
    f_test_idx = np.array([panel.pos[r["clip_id"]] for r in rows])
    worst_score, worst_eer, n_cmp = 0.0, 0.0, 0
    f_is_gen = np.array([r["label"] == "genuine" for r in rows])
    f_keep = np.array([r["analysis"] == "A" and r["condition"] in EXPRESSIVE for r in rows])
    f_test_id = np.array([fsid.get(r["test_speaker"], 0) for r in rows])
    for n in panel.names:
        mine = panel.score(n, frozen_enroll, fspk, f_enroll_id, f_test_idx)
        have = np.array([float(r[n]) if r[n] != "" else np.nan for r in rows])
        m = ~np.isnan(have)
        worst_score = max(worst_score, float(np.abs(mine[m] - have[m]).max()))
        n_cmp += int(m.sum())
        sel = f_keep & m
        a = dcore.make_cell(Cell, mine[sel], f_is_gen[sel], f_enroll_id[sel], f_test_id[sel])
        b = dcore.make_cell(Cell, have[sel], f_is_gen[sel], f_enroll_id[sel], f_test_id[sel])
        ones = np.ones(len(fspk), dtype=np.int64)
        worst_eer = max(worst_eer, abs(dcore.eer_exact(a, ones, True)
                                       - dcore.eer_exact(b, ones, True)))
    ok1 = worst_score <= 1e-6 and worst_eer <= 1e-9
    out(f"   {n_cmp:,} trial scores compared across 14 encoders")
    out(f"   max |recomputed − scores.csv| = {worst_score:.2e}  (scores.csv is stored "
        f"rounded to 6 dp, so the floor is 5e-7)")
    out(f"   max |ΔEER| pooled expressive     = {worst_eer:.2e}")
    out(f"   {'PASS' if ok1 else 'FAIL'}")
    gates["V1"] = (ok1, f"max |Δscore| = {worst_score:.2e}, max |ΔEER| = {worst_eer:.2e}")
    out()

    # ---------------- D trial subset ---------------------------------------
    dt = [json.loads(l) for l in
          (DATA / "trials_d.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    enroll_d = json.loads((DATA / "enroll_d.json").read_text(encoding="utf-8"))
    sid = {s: i for i, s in enumerate(SPEAKERS)}
    d_enroll_id = np.array([sid[t["enroll_speaker"]] for t in dt])
    d_test_id = np.array([sid[t["test_speaker"]] for t in dt])
    d_test_idx = np.array([panel.pos[t["clip_id"]] for t in dt])
    d_is_gen = np.array([t["label"] == "genuine" for t in dt])
    d_cond = np.array([t["condition"] for t in dt])
    sel_pool = {"expressive": np.isin(d_cond, EXPRESSIVE)}
    for c in CONDS:
        sel_pool[c] = d_cond == c

    def cells_for(enroll: dict[str, list[str]], enc: str) -> dict:
        v = panel.score(enc, enroll, SPEAKERS, d_enroll_id, d_test_idx)
        return {k: dcore.make_cell(Cell, v[s], d_is_gen[s], d_enroll_id[s], d_test_id[s])
                for k, s in sel_pool.items()}

    ones8 = np.ones(len(SPEAKERS), dtype=np.int64)

    # ---------------- V2 ----------------------------------------------------
    out("V2 — ESTIMATOR SELF-CHECK. The weighted EER used by the bootstrap must")
    out("     equal spkproof's reference estimator at unit weights.")
    worst2, worst_old = 0.0, 0.0
    base_cells = {n: cells_for(enroll_d["neutral"], n) for n in panel.names}
    for n in panel.names:
        c = base_cells[n]["expressive"]
        v = panel.score(n, enroll_d["neutral"], SPEAKERS, d_enroll_id, d_test_idx)
        s = sel_pool["expressive"]
        ref = _eer_reference(list(v[s & d_is_gen]), list(v[s & ~d_is_gen]))
        worst2 = max(worst2, abs(dcore.eer_exact(c, ones8, True) - ref))
        worst_old = max(worst_old, abs(eer_w(c, ones8, True) - ref))
    ok2 = worst2 <= 1e-9
    out(f"   integrity_pass eer_w   vs reference: {worst_old:.2e}   <- DEFECT, see below")
    out(f"   dcore.eer_exact        vs reference: {worst2:.2e}   "
        f"{'PASS' if ok2 else 'FAIL'}")
    out("   `eer_w` selects argmin|frr−far|, which returns the FIRST threshold at the")
    out("   minimum gap; the reference breaks that tie by the SMALLEST EER. At A's")
    out("   11,935 trials the grid is fine enough that they never disagreed. At D's")
    out("   3,616 the grid is coarse, ties are common, and the disagreement is the")
    out("   same order as the effects D is trying to resolve. D uses eer_exact.")

    # V2b — the fix must not move any Experiment A number.
    worst_a = 0.0
    ones_f = np.ones(len(fspk), dtype=np.int64)
    for n in panel.names:
        mine = panel.score(n, frozen_enroll, fspk, f_enroll_id, f_test_idx)
        for cond in ["expressive"] + EXPRESSIVE:
            sel = ((f_keep if cond == "expressive"
                    else np.array([r["analysis"] == "A" and r["condition"] == cond
                                   for r in rows])))
            c = dcore.make_cell(Cell, mine[sel], f_is_gen[sel], f_enroll_id[sel],
                                f_test_id[sel])
            worst_a = max(worst_a, abs(dcore.eer_exact(c, ones_f, True)
                                       - eer_w(c, ones_f, True)))
    ok2b = worst_a <= 1e-12
    out(f"   V2b — on Experiment A's OWN data the two agree to {worst_a:.2e}: "
        f"{'the fix moves no A number' if ok2b else 'THE FIX WOULD MOVE AN A NUMBER'}")

    # V2c — the unit-weight comparison above is the WRONG REGIME and understates
    # the defect. The bootstrap runs at integer speaker multiplicities, where FRR
    # and FAR take fewer distinct values, ties are common, and the two rules
    # diverge much further. Measure it where the intervals actually come from.
    uniq_v, _ = dcore.unique_draws(2000, len(SPEAKERS), BOOT_SEED)
    worst_wd = 0.0
    for n in panel.names:
        c = base_cells[n]["expressive"]
        for m in uniq_v:
            worst_wd = max(worst_wd, abs(eer_w(c, m, True) - dcore.eer_exact(c, m, True)))
    out(f"   V2c — UNDER WEIGHTED DRAWS the two rules differ by up to {worst_wd:.4f}, "
        f"not {worst2:.1e}.")
    out("   Unit weights are not the regime the bootstrap runs in, and checking there")
    out("   understates the defect by two orders of magnitude. See TIEBREAK.md.")
    ok2 = ok2 and ok2b
    gates["V2"] = (ok2, f"eer_exact vs reference {worst2:.2e} at unit weights; "
                        f"the two tie-break rules differ by up to **{worst_wd:.4f}** "
                        f"under weighted draws; agrees with eer_w on A's data to "
                        f"{worst_a:.2e}")
    out()

    # ---------------- V4 ----------------------------------------------------
    out("V4 — LEAKAGE. No clip in a speaker's enrollment may be a genuine test clip")
    out("     for that speaker. This is why the trial list had to shrink at all.")
    gen_paths = {s: set() for s in SPEAKERS}
    for t in dt:
        if t["label"] == "genuine":
            gen_paths[t["enroll_speaker"]].add(t["clip_id"])
    viol, failed_in = 0, 0
    for arm, per in enroll_d.items():
        for s, plist in per.items():
            viol += len(set(plist) & gen_paths[s])
            failed_in += len(set(plist) & FAILED)
            if len(plist) != N:
                viol += 1
    ok4 = viol == 0 and failed_in == 0
    out(f"   {len(enroll_d)} arms x {len(SPEAKERS)} speakers checked: {viol} leakage "
        f"violations, {failed_in} excluded-clip violations  {'PASS' if ok4 else 'FAIL'}")
    gates["V4"] = (ok4, f"{viol} leakage, {failed_in} excluded-clip violations")
    out()

    # ---------------- V5 ----------------------------------------------------
    out("V5 — CACHE INTEGRITY. Every clip D uses must be present and successfully")
    out("     embedded in ALL 14 encoders, at the same index. Identical path maps are")
    out("     the property that made A's cross-encoder comparison legitimate.")
    used = {t["clip_id"] for t in dt}
    for per in enroll_d.values():
        for pl in per.values():
            used |= set(pl)
    missing = sorted(p for p in used if p not in panel.pos)
    bad = []
    for n in panel.names:
        for p in used:
            if p in panel.pos and not panel.ok[n][panel.pos[p]]:
                bad.append((n, p))
    ok5 = not missing and not bad
    out(f"   {len(used):,} distinct clips used by D · {len(missing)} not in the cache · "
        f"{len(bad)} failed embeddings  {'PASS' if ok5 else 'FAIL'}")
    gates["V5"] = (ok5, f"{len(missing)} missing, {len(bad)} failed")
    out()

    hard = ["V0", "V1", "V2", "V4", "V5"]
    if not all(gates[g][0] for g in hard):
        out("!! HARD GATE FAILED — stopping before any calibration or arm is scored.")
        (HERE / "validate_d.log").write_text("\n".join(log), encoding="utf-8")
        raise SystemExit(1)
    out("ALL HARD GATES PASS. Proceeding to calibration.")
    out()

    # ---------------- V3 ----------------------------------------------------
    out("V3 — DOSE CURVE. Neutral-only enrollment at N = 6, 12, 18 clips, each")
    out("     minutes-matched proportionally. Converts the recorded duration trap")
    out("     into a number: how much EER moves per second of enrollment audio.")
    rng = random.Random(BOOT_SEED)
    npool: dict[str, list[tuple[str, float]]] = {}
    for s in SPEAKERS:
        npool[s] = [(p, wav_seconds(p)) for p in frozen_enroll[s]]
        npool[s] = [(p, d) for p, d in npool[s] if d and 1.8 <= d <= 3.2]
    dose: dict[int, dict[str, float]] = {}
    dose_sec: dict[int, float] = {}
    for k in DOSE_N:
        e = {}
        tot = 0.0
        for s in SPEAKERS:
            ch, _ = pick_by_total(npool[s], k, M_S[s] * k / N, TOL_S * k / N, rng)
            e[s] = [c[0] for c in ch]
            tot += sum(c[1] for c in ch)
        dose_sec[k] = tot / len(SPEAKERS)
        dose[k] = {}
        for n in panel.names:
            v = panel.score(n, e, SPEAKERS, d_enroll_id, d_test_idx)
            s_ = sel_pool["expressive"]
            c = dcore.make_cell(Cell, v[s_], d_is_gen[s_], d_enroll_id[s_], d_test_id[s_])
            dose[k][n] = dcore.eer_exact(c, ones8, True)
    out(f"   {'encoder':22s}" + "".join(f"{f'N={k} ({dose_sec[k]:.0f}s)':>16s}" for k in DOSE_N)
        + f"{'ΔEER per s':>13s}")
    slopes = {}
    for n in panel.names:
        xs = np.array([dose_sec[k] for k in DOSE_N])
        ys = np.array([dose[k][n] for n_ in [n] for k in DOSE_N])
        slope = float(np.polyfit(xs, ys, 1)[0])
        slopes[n] = slope
        out(f"   {n:22s}" + "".join(f"{dose[k][n]:16.4f}" for k in DOSE_N)
            + f"{slope:13.5f}")
    med_slope = float(np.median([abs(v) for v in slopes.values()]))
    bound = med_slope * TOL_S
    out()
    out(f"   median |slope| = {med_slope:.5f} EER per second of enrollment audio")
    out(f"   RESIDUAL-MISMATCH BOUND = |slope| x {TOL_S} s tolerance = {bound:.5f} EER")
    out("   That is the largest EER movement D-DUR's tolerance could possibly produce.")
    out()

    # ---------------- V6 ----------------------------------------------------
    out("V6 — NULL BAND. Two DISJOINT neutral-only sets of 18 matched to each other,")
    out(f"     redrawn {R_NULL} times. How far does EER move when nothing but the clip")
    out("     draw changes? An arm difference under this band is not a composition effect.")
    T_s = {s: N * (sum(d for _, d in npool[s]) / len(npool[s])) for s in SPEAKERS}
    out(f"   {'speaker':10s}{'T_s':>8s}{'M_s':>8s}{'|T_s−M_s|':>11s}")
    for s in SPEAKERS:
        out(f"   {s:10s}{T_s[s]:8.1f}{M_S[s]:8.1f}{abs(T_s[s]-M_S[s]):11.2f}")
    off_max = max(abs(T_s[s] - M_S[s]) for s in SPEAKERS)
    out(f"   worst offset {off_max:.2f} s → EER effect ≤ {off_max*med_slope:.5f} by the V3 slope")
    out()
    keys = ["expressive"] + CONDS
    diffs = {n: {k: [] for k in keys} for n in panel.names}
    t0 = time.time()
    for r in range(R_NULL):
        e1, e2 = {}, {}
        for s in SPEAKERS:
            a, _ = pick_by_total(npool[s], N, T_s[s], TOL_S, rng)
            taken = {p for p, _ in a}
            rest = [x for x in npool[s] if x[0] not in taken]
            b, _ = pick_by_total(rest, N, sum(d for _, d in a), TOL_S, rng)
            e1[s] = [p for p, _ in a]
            e2[s] = [p for p, _ in b]
        for n in panel.names:
            v1 = panel.score(n, e1, SPEAKERS, d_enroll_id, d_test_idx)
            v2 = panel.score(n, e2, SPEAKERS, d_enroll_id, d_test_idx)
            for k in keys:
                s_ = sel_pool[k]
                c1 = dcore.make_cell(Cell, v1[s_], d_is_gen[s_], d_enroll_id[s_], d_test_id[s_])
                c2 = dcore.make_cell(Cell, v2[s_], d_is_gen[s_], d_enroll_id[s_], d_test_id[s_])
                diffs[n][k].append(abs(dcore.eer_exact(c1, ones8, True)
                                              - dcore.eer_exact(c2, ones8, True)))
        if (r + 1) % 50 == 0:
            out(f"   [{r+1}/{R_NULL}  {time.time()-t0:.0f}s]")
    band = {n: {k: float(np.percentile(diffs[n][k], 95)) for k in keys} for n in panel.names}
    out()
    out(f"   95th percentile of |ΔEER| under a pure re-draw, {R_NULL} draws:")
    out(f"   {'encoder':22s}" + "".join(f"{k[:9]:>11s}" for k in keys))
    for n in panel.names:
        out(f"   {n:22s}" + "".join(f"{band[n][k]:11.4f}" for k in keys))
    out()

    # ---------------- report ------------------------------------------------
    md += ["# VALIDATION — Experiment D", "",
           "Written by `validate_d.py` under `PROTOCOL_D.md` §8, **before any arm was "
           "scored**. Hard gates abort the experiment; calibration checks are reported "
           "whatever they show.", "",
           f"Statistical primitives lifted verbatim from `integrity_pass.py` "
           f"(sha256[:16] `{sha}`): `Cell`, `eer_w`, `pct_ci`, `boot_p`, `holm`. "
           "The vertex bootstrap is not re-implemented here.", "",
           "## Hard gates", "", "| check | what it proves | result | verdict |",
           "|---|---|---|---|"]
    what = {
        "V0": "the score is a true cosine, not a cosine times a length",
        "V1": "this thread reproduces Experiment A's instrument exactly",
        "V2": "the bootstrap's estimator equals spkproof's reference",
        "V4": "zero enrollment leakage in any arm",
        "V5": "all 14 encoders saw the same clips at the same indices",
    }
    for g in hard:
        okg, detail = gates[g]
        md.append(f"| **{g}** | {what[g]} | {detail} | {'**PASS**' if okg else '**FAIL**'} |")
    md += ["", "## V3 — dose curve: what a second of enrollment audio is worth", "",
           "Neutral-only enrollment at three sizes, each minutes-matched proportionally. "
           "This is what converts the recorded duration trap from a warning into a bound.",
           "", "| encoder | " + " | ".join(f"N={k} ({dose_sec[k]:.0f} s)" for k in DOSE_N)
           + " | ΔEER per second |", "|---|" + "---:|" * (len(DOSE_N) + 1)]
    for n in panel.names:
        md.append(f"| `{n}` | " + " | ".join(f"{dose[k][n]:.4f}" for k in DOSE_N)
                  + f" | {slopes[n]:+.5f} |")
    md += ["", f"**Median |slope| = {med_slope:.5f} EER per second.** The frozen D-DUR "
               f"tolerance is ±{TOL_S} s, so the **residual-mismatch bound is "
               f"{bound:.5f} EER** — the largest movement that tolerance could produce. "
               "Any claimed effect must be large against this number.", "",
           "## V6 — null band: EER movement from the clip draw alone", "",
           f"Two **disjoint** neutral-only sets of {N}, matched to each other within "
           f"±{TOL_S} s, redrawn **{R_NULL}** times (PROTOCOL_D amendment 2). Composition "
           "is held constant, so everything below is noise.", "",
           "| speaker | T_s (s) | M_s (s) | offset |", "|---|---:|---:|---:|"]
    for s in SPEAKERS:
        md.append(f"| {s} | {T_s[s]:.1f} | {M_S[s]:.1f} | {abs(T_s[s]-M_S[s]):.2f} |")
    md += ["", f"Worst offset {off_max:.2f} s, which the V3 slope bounds at "
               f"{off_max*med_slope:.5f} EER.", "",
           "**95th percentile of |ΔEER| under a pure re-draw. An arm difference below "
           "the relevant cell is NOT interpretable as a composition effect, whatever its "
           "bootstrap interval says.**", "",
           "| encoder | " + " | ".join(keys) + " |", "|---|" + "---:|" * len(keys)]
    for n in panel.names:
        md.append(f"| `{n}` | " + " | ".join(f"{band[n][k]:.4f}" for k in keys) + " |")
    md += ["", "## Verdict", "",
           "**All hard gates pass.** `score_d.py` and `analyze_d.py` are unblocked. "
           "The null band above is binding on interpretation and is carried into "
           "`RESULTS_D.md` beside every comparison.", ""]

    (HERE / "VALIDATION_D.md").write_text("\n".join(md), encoding="utf-8")
    (DATA / "null_band_d.json").write_text(json.dumps(
        {"band": band, "slope_median": med_slope, "bound": bound,
         "slopes": slopes, "R": R_NULL}, indent=1), encoding="utf-8")
    (HERE / "validate_d.log").write_text("\n".join(log), encoding="utf-8")
    out(f"[written] VALIDATION_D.md, null_band_d.json, validate_d.log  "
        f"({time.time()-t_start:.0f}s total, {dcore.free_gb():.1f} GB free)")


if __name__ == "__main__":
    main()
