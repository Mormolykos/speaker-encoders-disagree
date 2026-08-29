"""ATTACK ROUND 5 — is alpha_ratio a valid measure ACROSS different F0?

Round 4 established that neutral and shouted speech share NO F0 range at all in
this corpus: eight speakers, zero semitones of overlap. F0 and vocal effort are
completely confounded here, so no amount of matching, regression or resampling
can separate them from the recordings. The corpus cannot answer it.

What CAN be answered without any recording is whether the METRIC is valid across
F0 in the first place. Build a signal whose spectral envelope is FIXED and whose
F0 is swept over the observed range. Any movement in alpha_ratio is then pure
arithmetic: a higher F0 spaces the harmonics further apart, so a fixed band
contains fewer of them and more inter-harmonic valley, and a band-mean in dB
falls for no physiological reason whatsoever.

  If alpha_ratio moves by roughly the -11 dB seen in the corpus when only F0
  changes, then the headline of Experiment B is a restatement of the pitch
  result and carries no independent information.

Three envelopes are tested so the answer does not depend on one arbitrary choice:
flat, a -12 dB/octave source tilt (typical of modal phonation), and a formant
envelope. Additive synthesis, no vocal tract model, no claims about realism —
the point is only that the envelope does not change while F0 does.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

from atlas import SR, descriptors  # noqa: E402

DUR = 2.0
F0S = [110, 130, 150, 175, 200, 235, 275, 320]      # covers 7 st to 24 st
FORMANTS = [(700, 80), (1220, 90), (2600, 120)]


def synth(f0: float, envelope: str, seed=0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(int(DUR * SR)) / SR
    # small natural jitter so the signal is not a perfect comb
    f = f0 * (1 + 0.004 * np.sin(2 * np.pi * 4.3 * t) + 0.002 * rng.standard_normal(t.size))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros_like(t)
    k = 1
    while k * f0 < SR / 2 - 100:
        fk = k * f0
        if envelope == "flat":
            a = 1.0
        elif envelope == "tilt12":
            a = (f0 / fk) ** 2                      # -12 dB/octave
        else:                                       # formant envelope
            a = (f0 / fk) ** 2
            g = 0.0
            for fc, bw in FORMANTS:
                g += 1.0 / (1.0 + ((fk - fc) / bw) ** 2)
            a *= (0.05 + g)
        x += a * np.sin(k * ph)
        k += 1
    x += 0.0005 * rng.standard_normal(t.size)
    return x / (np.max(np.abs(x)) + 1e-12)


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    out("=" * 100)
    out("ATTACK ROUND 5 — DOES alpha_ratio MOVE WHEN ONLY F0 MOVES?")
    out("Spectral envelope held FIXED. Any movement is arithmetic, not phonation.")
    out("=" * 100)
    out()
    out("Observed in the corpus: shouting is +11.3 semitones and -11.7 dB alpha_ratio.")
    out("A speaker at 150 Hz neutral reaches about 285 Hz when shouting.")
    out()

    for env in ("flat", "tilt12", "formant"):
        out(f"--- envelope: {env} " + "-" * 60)
        out(f"{'F0 Hz':>7s}{'semitones':>11s}{'alpha_ratio':>13s}"
            f"{'hammarberg':>13s}{'h1_h2':>9s}")
        out("-" * 100)
        base = None
        rows = []
        for f0 in F0S:
            d = descriptors(synth(f0, env))
            st = 12 * np.log2(f0 / 100.0)
            rows.append((f0, st, d["alpha_ratio"], d["hammarberg"], d["h1_h2"]))
            out(f"{f0:7d}{st:11.1f}{d['alpha_ratio']:13.2f}"
                f"{d['hammarberg']:13.2f}{d['h1_h2']:9.2f}")
        # the corpus contrast: ~150 Hz -> ~285 Hz
        lo = min(rows, key=lambda r: abs(r[0] - 150))
        hi = min(rows, key=lambda r: abs(r[0] - 275))
        out(f"   {lo[0]} Hz -> {hi[0]} Hz  ({hi[1]-lo[1]:+.1f} st, the corpus excursion)")
        out(f"      d alpha_ratio {hi[2]-lo[2]:+.2f} dB   "
            f"d hammarberg {hi[3]-lo[3]:+.2f} dB   d h1_h2 {hi[4]-lo[4]:+.2f} dB")
        share = abs(hi[2] - lo[2]) / 11.7 * 100
        out(f"      that is {share:.0f}% of the -11.7 dB alpha_ratio effect "
            f"attributed to shouting")
        out()

    out("=" * 100)
    out("READING THIS")
    out("A large movement here means alpha_ratio cannot be compared across")
    out("conditions that differ in F0, and the corpus has ZERO F0 overlap between")
    out("neutral and shouting. A small movement means the metric is not the")
    out("problem — but the confound in the recordings remains, because nothing")
    out("here rules out that effort and pitch simply travel together.")
    out("=" * 100)

    (HERE / "ATTACK_B5.md").write_text(
        "# Attack round 5 — metric validity across F0\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE / 'ATTACK_B5.md'}")


if __name__ == "__main__":
    main()
