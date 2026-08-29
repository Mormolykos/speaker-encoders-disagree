"""VOCAL TREMOR — a 4-8 Hz modulation of pitch and loudness.

Added 2026-08-29 because the owner, who directed the recording sessions, said of
the fear condition: "it has a trembling voice."

That is a mechanism, and the atlas is blind to it. Every descriptor in `atlas.py`
is either a per-FRAME perturbation (`f0_perturb`, `amp_perturb` — 10 ms scale,
which is jitter and shimmer) or an average over the whole clip. Tremor lives
between those two: a slow, roughly periodic modulation at 3-12 Hz, which is
about 30-100 frames. Neither scale can see it.

WHY THESE MEASURES SHOULD PASS THE F0 GATE
------------------------------------------
Modulation DEPTH of the F0 contour is measured in semitones, and modulation RATE
in Hz. Neither refers to a fixed frequency band of the audio spectrum, so the
harmonic-spacing artifact that destroyed `alpha_ratio` cannot reach them. Depth
of the amplitude envelope is a difference of logs, so it is gain-invariant too.
That is an argument, not a result — `gate_f0.py` decides.

WHAT IS MEASURED
----------------
On each sufficiently long voiced run:
  - the F0 contour in semitones, and the frame log-energy in dB
  - detrended, windowed, and transformed to a modulation spectrum
  - `*_rate`  : frequency of the largest peak in 3-12 Hz
  - `*_depth` : peak-to-peak modulation at that rate (semitones / dB)
  - `*_index` : share of modulation power falling in 3-12 Hz, 0 to 1

`*_index` is the one that answers "is it trembling" without assuming a rate.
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

from atlas import (HOP, LAG_MAX, LAG_MIN, NFFT, SR, VOICE_E, VOICE_R,  # noqa: E402
                   _frames, _runs)

FRAME_HZ = SR / HOP            # 100 Hz
TREM_LO, TREM_HI = 3.0, 12.0
MIN_RUN = 40                   # frames = 0.40 s, two full cycles at 5 Hz
TREMOR_FEATURES = ["trem_f0_rate", "trem_f0_depth", "trem_f0_index",
                   "trem_amp_rate", "trem_amp_depth", "trem_amp_index",
                   "trem_runs_used", "trem_runs_dropped"]
JUMP_ST = 3.0        # a frame-to-frame F0 jump this big is a tracking error
JUMP_FRAC = 0.05     # more than 5% of such jumps in a run and the run is unusable


def _mod_spectrum(x: np.ndarray):
    """Modulation spectrum of one contour. Returns (freqs, amplitude)."""
    n = x.size
    x = x - np.polyval(np.polyfit(np.arange(n), x, 2), np.arange(n))  # detrend
    w = np.hanning(n)
    # amplitude scaling so a sinusoid of peak-to-peak D reads D/2 at its bin
    X = np.abs(np.fft.rfft(x * w, n=max(256, 2 ** int(np.ceil(np.log2(n * 4))))))
    X *= 2.0 / np.sum(w)
    f = np.fft.rfftfreq(max(256, 2 ** int(np.ceil(np.log2(n * 4)))), 1.0 / FRAME_HZ)
    return f, X


def tremor(w: np.ndarray) -> dict[str, float]:
    out = {k: np.nan for k in TREMOR_FEATURES}
    if w.size < HOP * (MIN_RUN + 8):
        return out
    rms_clip = float(np.sqrt(np.mean(w ** 2)))
    if rms_clip <= 0:
        return out
    w = w / rms_clip

    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    frms = np.sqrt(np.mean(F ** 2, axis=1))
    spec = np.fft.rfft(F * np.hanning(F.shape[1])[None, :], n=NFFT, axis=1)
    power = spec.real ** 2 + spec.imag ** 2
    ac = np.fft.irfft(power, n=NFFT, axis=1)[:, :LAG_MAX + 1]
    z = ac[:, :1].copy()
    z[z <= 0] = 1e-12
    seg = (ac / z)[:, LAG_MIN:LAG_MAX + 1]
    k = np.argmax(seg, axis=1)
    lag = k + LAG_MIN
    peak = seg[np.arange(len(seg)), k]
    voiced = (peak >= VOICE_R) & (frms >= VOICE_E)
    if voiced.sum() < MIN_RUN:
        return out

    # SUB-SAMPLE LAG by parabolic interpolation of the autocorrelation peak.
    # Without this the lag is an integer, so F0 = SR/lag is quantised at about
    # 0.1 semitone near 150 Hz — and the step size itself CHANGES with F0. The
    # first version of this file measured that quantisation instead of tremor
    # and every descriptor failed the gate for that reason alone.
    ki = np.clip(k, 1, seg.shape[1] - 2)
    r = np.arange(seg.shape[0])
    y0, y1, y2 = seg[r, ki - 1], seg[r, ki], seg[r, ki + 1]
    den = (y0 - 2 * y1 + y2)
    delta = np.where(np.abs(den) > 1e-12, 0.5 * (y0 - y2) / np.where(den == 0, 1, den), 0.0)
    lag_f = ki + LAG_MIN + np.clip(delta, -0.5, 0.5)

    st = 12.0 * np.log2(SR / lag_f / 100.0)
    db = 20.0 * np.log10(np.maximum(frms, 1e-12))

    # walk the voiced runs; only runs long enough to resolve 3 Hz are used
    idx, i, runs = np.flatnonzero(voiced), 0, []
    for ln in _runs(voiced):
        if ln >= MIN_RUN:
            runs.append(idx[i:i + ln])
        i += ln
    if not runs:
        return out

    acc = {k: [] for k in TREMOR_FEATURES}
    n_run, n_drop = 0, 0
    for r in runs:
        n_run += 1
        # GUARD. An F0 track that jumps octaves produces enormous fake tremor:
        # diagnosed on a flat-spectrum test signal at 275 Hz, where 15% of frames
        # mistracked and the contour scatter went from 0.35 to 4.35 semitones.
        # Tracking is hardest exactly where this experiment looks — whispered and
        # shouted speech — so a run whose contour jumps like that is DISCARDED
        # rather than measured. Discarded, not repaired: a repaired track is a
        # guess about what the voice did.
        jumps = np.abs(np.diff(st[r]))
        if jumps.size and float(np.mean(jumps > JUMP_ST)) > JUMP_FRAC:
            n_drop += 1
            continue
        for tag, sig in (("f0", st[r]), ("amp", db[r])):
            f, X = _mod_spectrum(sig)
            band = (f >= TREM_LO) & (f <= TREM_HI)
            tot = (f > 0.5) & (f <= 25.0)
            if not band.any() or X[tot].sum() <= 0:
                continue
            k = int(np.argmax(X[band]))
            acc[f"trem_{tag}_rate"].append(float(f[band][k]))
            acc[f"trem_{tag}_depth"].append(float(2.0 * X[band][k]))
            acc[f"trem_{tag}_index"].append(float(X[band].sum() / X[tot].sum()))
    for k, v in acc.items():
        if v:
            out[k] = float(np.mean(v))
    out["trem_runs_used"] = float(n_run - n_drop)
    out["trem_runs_dropped"] = float(n_drop)
    return out


def synth_tremor(f0: float, depth_st: float, rate: float = 5.0,
                 envelope: str = "formant", seed: int = 0) -> np.ndarray:
    """A voice with a KNOWN tremor: `depth_st` semitones peak-to-peak at `rate` Hz.

    `gate_f0.synth` carries only a 0.4% vibrato, about 0.07 semitones, which is
    below the F0 estimator's own resolution. Testing a tremor measure on it
    measures the estimator. Real vocal tremor is on the order of 0.3-1.5
    semitones, so the gate is run at a depth the measure is actually meant to see.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(2.0 * SR)) / SR
    mod = (depth_st / 2.0) * np.sin(2 * np.pi * rate * t)
    f = f0 * 2 ** (mod / 12.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros_like(t)
    k = 1
    while k * f0 < SR / 2 - 100:
        fk = k * f0
        if envelope == "flat":
            a = 1.0
        elif envelope == "tilt12":
            a = (f0 / fk) ** 2
        else:
            a = (f0 / fk) ** 2
            g = sum(1.0 / (1.0 + ((fk - fc) / bw) ** 2)
                    for fc, bw in ((700, 80), (1220, 90), (2600, 120)))
            a *= (0.05 + g)
        x += a * np.sin(k * ph)
        k += 1
    x += 0.0005 * rng.standard_normal(t.size)
    return x / (np.max(np.abs(x)) + 1e-12)


if __name__ == "__main__":
    # gate it before using it, per the standing rule
    from gate_f0 import F0S, synth

    print("DOES THE MEASURE SEE A TREMOR IT IS GIVEN? (formant envelope, 150 Hz)")
    print(f"{'true depth (st)':>16s}{'measured depth':>16s}{'measured rate':>15s}"
          f"{'index':>8s}")
    print("-" * 60)
    for d in (0.0, 0.25, 0.5, 1.0, 2.0):
        r = tremor(synth_tremor(150.0, d, 5.0))
        print(f"{d:16.2f}{r['trem_f0_depth']:16.3f}{r['trem_f0_rate']:15.2f}"
              f"{r['trem_f0_index']:8.3f}")
    print()

    print("F0 GATE AT A REALISTIC TREMOR DEPTH (1.0 st at 5 Hz, envelope fixed)")
    print(f"{'descriptor':20s}{'flat':>10s}{'tilt12':>10s}{'formant':>10s}"
          f"{'worst':>9s}   verdict")
    print("-" * 78)
    res2 = {}
    for env in ("flat", "tilt12", "formant"):
        rows = [tremor(synth_tremor(f0, 1.0, 5.0, env)) for f0 in F0S]
        for k in TREMOR_FEATURES:
            res2[(env, k)] = [r[k] for r in rows]
    for k in TREMOR_FEATURES:
        sw, line = [], f"{k:20s}"
        for env in ("flat", "tilt12", "formant"):
            v = np.array(res2[(env, k)], dtype=float)
            v = v[~np.isnan(v)]
            s = float(v.max() - v.min()) if v.size else float("nan")
            sw.append(s)
            line += f"{s:10.3f}"
        worst = np.nanmax(sw)
        tol = 1.0 if k.endswith("rate") else (0.5 if k.endswith("depth") else 0.10)
        print(line + f"{worst:9.3f}   "
              f"{'ADMISSIBLE' if worst <= tol else 'REJECTED'} (tol {tol})")
    print()

    print("OLD TEST, kept for the record — 0.07 st vibrato, below the estimator")
    print("Envelope fixed, F0 swept. A tremor measure must not respond to pitch.")
    print(f"{'descriptor':20s}{'flat':>10s}{'tilt12':>10s}{'formant':>10s}"
          f"{'worst':>9s}   verdict")
    print("-" * 78)
    res = {}
    for env in ("flat", "tilt12", "formant"):
        rows = [tremor(synth(f0, env)) for f0 in F0S]
        for k in TREMOR_FEATURES:
            res[(env, k)] = [r[k] for r in rows]
    for k in TREMOR_FEATURES:
        sw = []
        line = f"{k:20s}"
        for env in ("flat", "tilt12", "formant"):
            v = np.array(res[(env, k)], dtype=float)
            v = v[~np.isnan(v)]
            s = float(v.max() - v.min()) if v.size else float("nan")
            sw.append(s)
            line += f"{s:10.3f}"
        worst = np.nanmax(sw)
        # depth/index are unitless-ish; rate is Hz. Thresholds stated, not implied.
        tol = 1.0 if k.endswith("rate") else (0.5 if k.endswith("depth") else 0.10)
        print(line + f"{worst:9.3f}   "
              f"{'ADMISSIBLE' if worst <= tol else 'REJECTED'} (tol {tol})")
    print()
    print("NOTE: the synthetic signal carries a deliberate 4.3 Hz vibrato, so a")
    print("tremor measure SHOULD report something here. What must not change is")
    print("its value as F0 moves.")
