"""ATTACK ON EXPERIMENT B, round 3 — is alpha_ratio just F0 in disguise?

THE ATTACK
----------
`alpha_ratio` is mean dB over 50-1000 Hz minus mean dB over 1000-5000 Hz, and it
carries the headline: shouting moves it -11.7 dB across all eight speakers.

But shouting also raises F0 by +11.3 semitones — roughly 150 Hz to 285 Hz. The
harmonics of a 285 Hz voice are spaced twice as far apart as those of a 150 Hz
voice, so the low band contains about half as many harmonic peaks and more
inter-harmonic valley. **The mean dB in that band therefore falls for reasons
that are arithmetic, not physiological.** If that accounts for the effect, the
"vocal effort" finding is a restatement of the pitch finding and adds nothing.

THE TEST, and it needs no new audio
-----------------------------------
Inside NEUTRAL speech only — where vocal effort is roughly constant and F0 varies
naturally clip to clip — regress alpha_ratio on f0_med per speaker. The slope is
how many dB of alpha_ratio a semitone of F0 buys WITH EFFORT HELD CONSTANT.

Then predict:  predicted_delta = slope x (F0 delta observed for shouting)

  - If predicted ~ observed, alpha_ratio is F0 and the finding collapses.
  - If predicted is a small fraction of observed, something beyond pitch moved.

The same test is applied to `hammarberg`, and to `h1_h2` for scared.

WHY THIS IS NOT AIRTIGHT, stated before the numbers
---------------------------------------------------
Within-neutral F0 variation is small and is driven by prosody, not effort. The
slope estimated there may not extrapolate to a +11 semitone excursion, and
prosodic pitch changes are themselves mildly correlated with effort. So a small
predicted value weakens the attack but does not refute it. The decisive version
requires holding F0 constant by design, which this corpus cannot do.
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

HUMAN_EN = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
TARGETS = [("alpha_ratio", "Shouting"), ("hammarberg", "Shouting"),
           ("alpha_ratio", "Angry"), ("alpha_ratio", "Happy"),
           ("h1_h2", "Scared"), ("alpha_ratio", "Whisper")]


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    rows = defaultdict(list)
    for r in csv.DictReader(open(HERE / "atlas_features.csv", encoding="utf-8")):
        if r["speaker"] not in HUMAN_EN:
            continue
        rows[(r["speaker"], r["condition"])].append(r)

    def col(k, f):
        v = []
        for r in rows.get(k, []):
            try:
                v.append(float(r[f]))
            except (TypeError, ValueError):
                v.append(np.nan)
        return np.array(v, dtype=float)

    def paired(spk, cond, f):
        """Same-phrase delta, so this matches the atlas exactly."""
        a = {r["phrase"]: r for r in rows.get((spk, cond), [])}
        b = {r["phrase"]: r for r in rows.get((spk, "Neutral"), [])}
        d = []
        for p in set(a) & set(b):
            try:
                d.append(float(a[p][f]) - float(b[p][f]))
            except (TypeError, ValueError):
                continue
        return float(np.mean(d)) if len(d) >= 10 else np.nan

    out("=" * 100)
    out("ATTACK ROUND 3 — IS THE SPECTRAL FINDING JUST F0?")
    out("Slope estimated INSIDE neutral speech, where effort is ~constant.")
    out("=" * 100)
    out()

    for feat, cond in TARGETS:
        out(f"--- {feat} / {cond} " + "-" * 60)
        out(f"{'speaker':10s}{'slope dB/st':>13s}{'r':>7s}{'dF0 (st)':>10s}"
            f"{'predicted':>11s}{'observed':>10s}{'explained':>11s}")
        out("-" * 100)
        expl = []
        for spk in HUMAN_EN:
            x = col((spk, "Neutral"), "f0_med")
            y = col((spk, "Neutral"), feat)
            m = ~(np.isnan(x) | np.isnan(y))
            if m.sum() < 50:
                out(f"{spk:10s}{'too few neutral clips':>40s}")
                continue
            x, y = x[m], y[m]
            slope, _ = np.polyfit(x, y, 1)
            r = float(np.corrcoef(x, y)[0, 1])
            df0 = paired(spk, cond, "f0_med")
            obs = paired(spk, cond, feat)
            if cond == "Whisper":
                df0 = np.nan          # F0 not measurable for whisper
            pred = slope * df0
            frac = pred / obs if (obs == obs and abs(obs) > 1e-9) else np.nan
            expl.append(frac)
            out(f"{spk:10s}{slope:13.3f}{r:7.2f}{df0:10.2f}"
                f"{pred:11.2f}{obs:10.2f}{frac*100:10.0f}%")
        e = [x for x in expl if x == x]
        if e:
            out(f"   median share of the observed effect explained by F0 alone: "
                f"{np.median(e)*100:.0f}%")
            v = ("THE FINDING COLLAPSES INTO F0" if np.median(e) > 0.7 else
                 "F0 explains a substantial minority — must be reported" if np.median(e) > 0.3 else
                 "F0 does not account for it")
            out(f"   -> {v}")
        else:
            out("   NOT TESTABLE for this cell (F0 not measurable).")
        out()

    out("=" * 100)
    out("SECOND FORM OF THE SAME ATTACK — partial correlation.")
    out("Across the 8 speakers, does the per-speaker F0 delta predict the")
    out("per-speaker spectral delta? If the two are locked together across")
    out("people, they are not independent observations about shouting.")
    out("=" * 100)
    for feat in ("alpha_ratio", "hammarberg"):
        d0 = np.array([paired(s, "Shouting", "f0_med") for s in HUMAN_EN])
        d1 = np.array([paired(s, "Shouting", feat) for s in HUMAN_EN])
        m = ~(np.isnan(d0) | np.isnan(d1))
        r = float(np.corrcoef(d0[m], d1[m])[0, 1]) if m.sum() > 3 else np.nan
        out(f"   corr(dF0, d{feat}) across {int(m.sum())} speakers = {r:+.2f}"
            f"   {'-> locked together' if abs(r) > 0.7 else '-> not locked'}")

    (HERE / "ATTACK_B3.md").write_text(
        "# Attack on Experiment B — is it just F0?\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE / 'ATTACK_B3.md'}")


if __name__ == "__main__":
    main()
