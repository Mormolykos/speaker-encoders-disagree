"""THE DECISIVE TEST — does tremor separate FEAR from ANGER?

Fear-versus-neutral is easy and worthless: every high-arousal state differs from
neutral. The literature's standing failure is FEAR VERSUS ANGER, because both are
high arousal and arousal dominates speech acoustics. Discrete-emotion
classification from acoustics runs around 40% correct for exactly this reason.

So the comparison here is Scared against Angry, never against Neutral.

WHY THIS CORPUS CAN ASK IT AND OTHERS CANNOT
--------------------------------------------
Published emotional-speech corpora carry different emotions on DIFFERENT
sentences, so any fear/anger acoustic difference is confounded with a lexical
one. Here the same speaker says the SAME phrase in both states in the same
session, so the pairing removes content, speaker and channel at once:

    delta(speaker, phrase) = descriptor(Scared clip) - descriptor(Angry clip)

PRE-REGISTERED BEFORE LOOKING (2026-08-29)
------------------------------------------
H-FA1  Tremor DEPTH is higher in fear than in anger, same direction in 8/8.
H-FA2  Tremor INDEX rises with it. Depth without index is broadband amplitude
       variability, not tremor, and does NOT support the hypothesis. On the one
       speaker previewed, index barely moved — so this is the clause most likely
       to fire.
H-FA3  The arousal descriptors (f0_med, voiced_frac, artic_rate) do NOT separate
       the two, reproducing the field's failure on this corpus. If they DO
       separate them here, this corpus is unusually easy and a tremor result
       proves nothing.

FALSIFIED IF: depth rises without index (H-FA2 fails), or fewer than 7 of 8
speakers agree in direction, or the arousal features separate the states just as
well (H-FA3 fails), or the effect reverses on the duration-matched subset.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

from tremor import TREMOR_FEATURES  # noqa: E402

B = 20_000
SEED = 20260829
HUMAN_EN = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
TREMOR = [f for f in TREMOR_FEATURES if not f.startswith("trem_runs")]
AROUSAL = ["f0_med", "f0_iqr", "voiced_frac", "artic_rate", "voiced_run_med",
           "amp_perturb"]
DIAG = ["trem_runs_used", "trem_runs_dropped"]
DUR_TOL = 0.15


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    tab = {}
    for r in csv.DictReader(open(HERE / "atlas_features.csv", encoding="utf-8")):
        k = (r["speaker"], r["condition"], r["phrase"])
        if k not in tab:
            tab[k] = r

    def num(r, f):
        try:
            return float(r[f])
        except (TypeError, ValueError, KeyError):
            return np.nan

    def paired(spk, f, a="Scared", b="Angry", dur_matched=False):
        pa = {p for (s, c, p) in tab if s == spk and c == a}
        pb = {p for (s, c, p) in tab if s == spk and c == b}
        d = []
        for p in pa & pb:
            ra, rb = tab[(spk, a, p)], tab[(spk, b, p)]
            if dur_matched:
                da, db = num(ra, "dur_sec"), num(rb, "dur_sec")
                if not (db and 1 - DUR_TOL <= da / db <= 1 + DUR_TOL):
                    continue
            x, y = num(ra, f), num(rb, f)
            if x == x and y == y:
                d.append(x - y)
        return (float(np.mean(d)), len(d)) if len(d) >= 10 else (np.nan, len(d))

    rng = np.random.default_rng(SEED)

    def boot(v):
        v = v[~np.isnan(v)]
        if v.size < 3:
            return np.nan, np.nan, np.nan
        m = np.sort(v[rng.integers(0, v.size, size=(B, v.size))].mean(axis=1))
        p = min(1.0, 2 * min((1 + np.sum(m >= 0)) / (B + 1),
                             (1 + np.sum(m <= 0)) / (B + 1)))
        return float(m[int(B * .025)]), float(m[int(B * .975)]), float(p)

    out("=" * 104)
    out("FEAR vs ANGER — the comparison the literature cannot do")
    out("Same speaker, SAME PHRASE, same session. Scared minus Angry.")
    out("Neutral is not used: every high-arousal state beats neutral, which is why")
    out("that comparison is worthless.")
    out("=" * 104)
    out()

    out("PAIRED PHRASES PER SPEAKER")
    for spk in HUMAN_EN:
        _, n = paired(spk, "f0_med")
        out(f"   {spk:10s}{n:6d}")
    out()

    for title, feats in (("H-FA1/2 — TREMOR", TREMOR),
                         ("H-FA3 — AROUSAL (these SHOULD fail to separate)", AROUSAL),
                         ("DIAGNOSTIC — F0 tracking guard, not a finding", DIAG)):
        out("=" * 104)
        out(title)
        out("=" * 104)
        out(f"{'descriptor':18s}{'mean d':>10s}{'signs':>8s}{'95% CI':>22s}"
            f"{'p':>9s}{'dur-matched':>13s}   reading")
        out("-" * 104)
        for f in feats:
            v = np.array([paired(spk, f)[0] for spk in HUMAN_EN], dtype=float)
            vv = v[~np.isnan(v)]
            if vv.size < 3:
                out(f"{f:18s}   too few speakers with data — reported")
                continue
            lo, hi, p = boot(v)
            k = int((vv > 0).sum())
            dm = np.array([paired(spk, f, dur_matched=True)[0] for spk in HUMAN_EN])
            dm = dm[~np.isnan(dm)]
            dmm = float(dm.mean()) if dm.size >= 3 else np.nan
            sep = (lo > 0 or hi < 0) and (k == vv.size or k == 0)
            rev = dmm == dmm and np.sign(dmm) != np.sign(vv.mean())
            read = ("SEPARATES" if sep and not rev else
                    "reverses on duration-matched subset" if sep and rev else
                    "does not separate")
            out(f"{f:18s}{vv.mean():+10.3f}{k:4d}/{vv.size:<3d}"
                f"[{lo:+9.3f},{hi:+9.3f}]{p:9.4f}{dmm:13.3f}   {read}")
        out()

    out("=" * 104)
    out("VERDICT ON THE PRE-REGISTERED CLAUSES")
    out("=" * 104)

    def sep_of(f):
        v = np.array([paired(spk, f)[0] for spk in HUMAN_EN], dtype=float)
        vv = v[~np.isnan(v)]
        if vv.size < 3:
            return False
        lo, hi, _ = boot(v)
        k = int((vv > 0).sum())
        return (lo > 0 or hi < 0) and (k == vv.size or k == 0)

    depth = any(sep_of(f) for f in ("trem_f0_depth", "trem_amp_depth"))
    index = any(sep_of(f) for f in ("trem_f0_index", "trem_amp_index"))
    arous = [f for f in AROUSAL if sep_of(f)]
    out(f"H-FA1 tremor DEPTH separates fear from anger : {depth}")
    out(f"H-FA2 tremor INDEX separates too             : {index}")
    out(f"H-FA3 arousal features FAIL to separate      : {not arous}")
    if arous:
        out(f"        but these DID separate: {arous}")
    out()
    if depth and index and not arous:
        out("   All three clauses hold. Tremor separates fear from anger on")
        out("   content-matched material where arousal features do not.")
    elif depth and not index:
        out("   H-FA2 FAILS. Depth moves and index does not, so what is being")
        out("   measured is broadband modulation, NOT tremor. The pre-registered")
        out("   reading is that this does not support the hypothesis.")
    elif arous:
        out("   H-FA3 FAILS. Arousal features separate these states in this")
        out("   corpus, so it does not reproduce the field's difficulty and a")
        out("   tremor result here would prove nothing about the hard case.")
    else:
        out("   Tremor does not separate fear from anger. Negative result.")

    (HERE / "FEAR_VS_ANGER.md").write_text(
        "# Fear vs anger\n\n```\n" + "\n".join(L) + "\n```\n", encoding="utf-8")
    print(f"\n[written] {HERE / 'FEAR_VS_ANGER.md'}")


if __name__ == "__main__":
    main()
