"""THE EMPIRICAL GATE — F0-invariance measured on real speech, not synthesis.

`gate_f0.py` swept F0 on synthetic signals with the envelope held exactly fixed
and reported an artifact budget of 1.16 dB for `hb_1k2k_2k5k` against 12.09 dB
for the `alpha_ratio` it replaces. That is a synthetic worst case built from three
narrow resonances, and a synthetic result is a hypothesis about real audio, not a
measurement of it.

THE REAL-AUDIO TEST
-------------------
Inside NEUTRAL speech only, F0 varies naturally from phrase to phrase while vocal
effort is roughly constant. A descriptor that is genuinely invariant to pitch
should be UNCORRELATED with F0 there. `alpha_ratio` is not: it correlates at
r = -0.05 to -0.41 across the eight speakers.

    if |r| for the new descriptor is not clearly smaller than |r| for
    alpha_ratio, the synthetic gate was optimistic and the replacement is not
    a replacement.

This can fail. If it does, Experiment B has no admissible spectral descriptor and
it stops there.

WHAT IT STILL CANNOT SHOW
-------------------------
Within-neutral F0 range is a few semitones; the shouting excursion is eleven, and
outside the observed range this says nothing. It also cannot separate effort from
pitch — nothing can, in this corpus, because the two ranges do not overlap at all.
A pass here means only that the measure is not obviously an artifact of harmonic
spacing on real voices.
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

from atlas import F0_ARTIFACT_BUDGET_DB  # noqa: E402

HUMAN_EN = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
CANDIDATES = ["hb_1k2k_2k5k", "hb_400_1k"]
INCUMBENTS = ["alpha_ratio", "hammarberg"]


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    rows = defaultdict(list)
    for r in csv.DictReader(open(HERE / "atlas_features.csv", encoding="utf-8")):
        if r["speaker"] in HUMAN_EN and r["condition"] == "Neutral":
            rows[r["speaker"]].append(r)

    out("=" * 100)
    out("EMPIRICAL F0 GATE — correlation with pitch inside NEUTRAL speech")
    out("An F0-invariant descriptor correlates at zero. Lower |r| is better.")
    out("=" * 100)
    out()
    feats = INCUMBENTS + CANDIDATES
    out(f"{'speaker':10s}{'n':>6s}{'F0 range (st)':>15s}" +
        "".join(f"{f[:15]:>17s}" for f in feats))
    out("-" * 100)

    acc = defaultdict(list)
    for spk in HUMAN_EN:
        rs = rows.get(spk, [])
        if len(rs) < 100:
            out(f"{spk:10s}{len(rs):6d}   too few neutral clips — reported")
            continue

        def c(f):
            v = []
            for r in rs:
                try:
                    v.append(float(r[f]))
                except (TypeError, ValueError):
                    v.append(np.nan)
            return np.array(v, dtype=float)

        f0 = c("f0_med")
        line = f"{spk:10s}{len(rs):6d}"
        rng = np.nanpercentile(f0, [5, 95])
        line += f"{f'{rng[0]:.1f}-{rng[1]:.1f}':>15s}"
        for f in feats:
            y = c(f)
            m = ~(np.isnan(f0) | np.isnan(y))
            r = float(np.corrcoef(f0[m], y[m])[0, 1]) if m.sum() > 30 else np.nan
            acc[f].append(abs(r))
            line += f"{r:>17.3f}"
        out(line)
    out()

    out(f"{'descriptor':20s}{'median |r|':>12s}{'max |r|':>10s}"
        f"{'synthetic budget dB':>22s}   verdict")
    out("-" * 100)
    ref = np.median(acc["alpha_ratio"]) if acc["alpha_ratio"] else np.nan
    for f in feats:
        v = [x for x in acc[f] if x == x]
        if not v:
            continue
        med, mx = float(np.median(v)), float(np.max(v))
        b = F0_ARTIFACT_BUDGET_DB.get(f, float("nan"))
        if f in INCUMBENTS:
            verdict = "incumbent — the measure being replaced"
        elif med < ref * 0.5:
            verdict = "PASSES — clearly less pitch-coupled than the incumbent"
        elif med < ref:
            verdict = "marginal — better but not clearly"
        else:
            verdict = "FAILS — no less pitch-coupled than what it replaces"
        out(f"{f:20s}{med:12.3f}{mx:10.3f}{b:22.2f}   {verdict}")
    out()
    out("Reference: median |r| for alpha_ratio is "
        f"{ref:.3f}. A replacement must beat that.")
    out()
    out("REMINDER OF WHAT A PASS DOES NOT BUY")
    out("  Neutral F0 spans a few semitones; shouting is eleven above it, with")
    out("  ZERO overlap. Nothing here licenses attributing an effect to vocal")
    out("  effort rather than to pitch. That needs a different corpus or the")
    out("  intervention test, and neither exists yet.")

    (HERE / "GATE_REAL.md").write_text(
        "# Empirical F0 gate\n\n```\n" + "\n".join(L) + "\n```\n", encoding="utf-8")
    print(f"\n[written] {HERE / 'GATE_REAL.md'}")


if __name__ == "__main__":
    main()
