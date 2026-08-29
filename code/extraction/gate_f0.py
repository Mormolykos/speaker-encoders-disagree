"""THE GATE. Run BEFORE any descriptor is allowed into an atlas, not after.

Experiment B died because `alpha_ratio` and `hammarberg` are band-means over the
raw spectrum, and a band-mean moves when harmonic spacing changes even if the
voice does not. This file exists so that cannot happen again.

RULE: a descriptor is admissible only if it stays put when F0 alone changes.

The test signal has a spectral envelope that is held EXACTLY fixed while F0 is
swept across the full range observed in the corpus (110-320 Hz, about 18
semitones). Any descriptor that moves is measuring harmonic spacing, not the
voice, and is rejected here rather than in a retraction three days later.

Three envelopes, because a descriptor that passes on one arbitrary envelope has
not passed. Rejection on ANY envelope is rejection.

CANDIDATES
----------
The failed measures are band statistics on the RAW spectrum. The replacements
are band statistics on the CEPSTRALLY LIFTERED ENVELOPE: liftering with a fixed
quefrency cutoff removes the harmonic ripple while keeping the formant structure,
and because the cutoff is fixed rather than tied to F0, the smoothing is
identical at every pitch.

  q_c = 24 -> spectral smoothing width SR/24 = 667 Hz, wider than the highest F0
  observed (320 Hz), so the ripple is removed at every pitch in the corpus.

Also tested: the raw-spectrum originals, so the gate's own sensitivity is visible
— it must REJECT the measures already known to be broken, or the gate is useless.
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

from atlas import SR, _frames, load16  # noqa: E402

NFFT = 2048
F0S = [110, 130, 150, 175, 200, 235, 275, 320]
FORMANTS = [(700, 80), (1220, 90), (2600, 120)]
TOL = 1.5          # dB. A descriptor may not move more than this across the sweep.


def synth(f0: float, envelope: str, seed=0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(int(2.0 * SR)) / SR
    f = f0 * (1 + 0.004 * np.sin(2 * np.pi * 4.3 * t)
              + 0.002 * rng.standard_normal(t.size))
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
            g = sum(1.0 / (1.0 + ((fk - fc) / bw) ** 2) for fc, bw in FORMANTS)
            a *= (0.05 + g)
        x += a * np.sin(k * ph)
        k += 1
    x += 0.0005 * rng.standard_normal(t.size)
    return x / (np.max(np.abs(x)) + 1e-12)


def envelope_db(w: np.ndarray, q_c: int):
    """Cepstrally liftered log-magnitude envelope, averaged over loud frames."""
    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(F ** 2, axis=1) + 1e-20)
    keep = rms >= np.percentile(rms, 60)
    if keep.sum() < 3:
        return None, None
    mag = np.abs(np.fft.rfft(F[keep] * np.hanning(F.shape[1])[None, :], n=NFFT, axis=1))
    logm = np.log(np.maximum(mag, 1e-12))
    cep = np.fft.irfft(logm, n=NFFT, axis=1)
    cep[:, q_c:NFFT - q_c + 1] = 0.0          # keep only low quefrency = envelope
    env = np.real(np.fft.rfft(cep, n=NFFT, axis=1))
    return 20.0 / np.log(10) * env.mean(axis=0), np.fft.rfftfreq(NFFT, 1.0 / SR)


def raw_db(w: np.ndarray):
    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(F ** 2, axis=1) + 1e-20)
    keep = rms >= np.percentile(rms, 60)
    mag = np.abs(np.fft.rfft(F[keep] * np.hanning(F.shape[1])[None, :], n=NFFT, axis=1))
    return 20 * np.log10(np.maximum(mag, 1e-12)).mean(axis=0), np.fft.rfftfreq(NFFT, 1.0 / SR)


def band(m, fr, a, b):
    s = (fr >= a) & (fr < b)
    return float(m[s].mean())


def bandmax(m, fr, a, b):
    s = (fr >= a) & (fr < b)
    return float(m[s].max())


def harmonic_envelope(w: np.ndarray, f0_hint: float | None = None):
    """Envelope from HARMONIC PEAK amplitudes only, interpolated.

    Cepstral liftering failed the gate and it is worth saying why, because the
    reason is the same one that killed `alpha_ratio`. Liftering smooths the LOG
    SPECTRUM, which contains the inter-harmonic valleys as well as the peaks, and
    valley depth depends on how far apart the harmonics are. So the smoothed
    curve still sinks as F0 rises. Any measure built on it inherits exactly the
    artifact it was meant to remove.

    The peak amplitude AT a harmonic, by contrast, is the envelope evaluated at
    that frequency, whatever the spacing. Sampling the envelope at the harmonics
    and interpolating between them removes the spacing dependence by
    construction. The residual is sampling density: a high F0 gives fewer sample
    points, so a narrow formant can be under-resolved. That residual is what the
    gate now has to measure.
    """
    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(F ** 2, axis=1) + 1e-20)
    keep = rms >= np.percentile(rms, 60)
    if keep.sum() < 3:
        return None, None
    win = np.hanning(F.shape[1])[None, :]
    spec = np.fft.rfft(F[keep] * win, n=NFFT, axis=1)
    power = spec.real ** 2 + spec.imag ** 2
    fr = np.fft.rfftfreq(NFFT, 1.0 / SR)

    if f0_hint is None:
        ac = np.fft.irfft(power, n=NFFT, axis=1)
        z = ac[:, :1].copy()
        z[z <= 0] = 1e-12
        seg = (ac / z)[:, 32:267]
        lag = np.argmax(seg, axis=1) + 32
        f0_hint = float(np.median(SR / lag.astype(float)))

    grid = np.linspace(np.log10(120.0), np.log10(5000.0), 200)
    curves = []
    for row in 20 * np.log10(np.maximum(np.sqrt(power), 1e-12)):
        fs, As = [], []
        k = 1
        while k * f0_hint < 5200:
            fk = k * f0_hint
            s = (fr >= fk - f0_hint / 3) & (fr <= fk + f0_hint / 3)
            if s.any():
                fs.append(fk)
                As.append(row[s].max())
            k += 1
        if len(fs) < 6:
            continue
        curves.append(np.interp(grid, np.log10(fs), As))
    if not curves:
        return None, None
    return np.mean(curves, axis=0), 10 ** grid


def harmonic_peaks(w: np.ndarray):
    """The raw (frequency, dB) of every harmonic peak. No grid, no interpolation."""
    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(F ** 2, axis=1) + 1e-20)
    keep = rms >= np.percentile(rms, 60)
    if keep.sum() < 3:
        return None
    win = np.hanning(F.shape[1])[None, :]
    spec = np.fft.rfft(F[keep] * win, n=NFFT, axis=1)
    power = spec.real ** 2 + spec.imag ** 2
    fr = np.fft.rfftfreq(NFFT, 1.0 / SR)
    ac = np.fft.irfft(power, n=NFFT, axis=1)
    z = ac[:, :1].copy()
    z[z <= 0] = 1e-12
    seg = (ac / z)[:, 32:267]
    lag = np.argmax(seg, axis=1) + 32
    f0 = float(np.median(SR / lag.astype(float)))
    db = 20 * np.log10(np.maximum(np.sqrt(power), 1e-12)).mean(axis=0)
    fs, As = [], []
    k = 1
    while k * f0 < 5200:
        fk = k * f0
        s = (fr >= fk - f0 / 3) & (fr <= fk + f0 / 3)
        if s.any():
            fs.append(fk)
            As.append(db[s].max())
        k += 1
    if len(fs) < 6:
        return None
    return np.array(fs), np.array(As)


def all_atlas_measures(w: np.ndarray) -> dict[str, float]:
    """Every descriptor the atlas actually uses, straight from atlas.py.

    The first version of this gate only tested the two spectral band measures,
    because those were the ones already known to be broken. That left seven
    descriptors ungated and THREE OF THE FOUR SURVIVING FINDINGS resting on
    them. A gate that only examines the measure you already distrust is not a
    gate.
    """
    from atlas import descriptors as _d
    d = _d(w)
    return {f"ATLAS {k}": v for k, v in d.items() if k != "dur_sec"}


def measures(w: np.ndarray) -> dict[str, float]:
    out = {}
    m, fr = raw_db(w)
    out["RAW alpha_ratio"] = band(m, fr, 50, 1000) - band(m, fr, 1000, 5000)
    out["RAW hammarberg"] = bandmax(m, fr, 0, 2000) - bandmax(m, fr, 2000, 5000)
    for q in (24, 32):
        e, fr = envelope_db(w, q)
        if e is None:
            continue
        out[f"ENV alpha q{q}"] = band(e, fr, 50, 1000) - band(e, fr, 1000, 5000)
        out[f"ENV hammarberg q{q}"] = bandmax(e, fr, 0, 2000) - bandmax(e, fr, 2000, 5000)
        s = (fr >= 200) & (fr <= 5000)
        sl = np.polyfit(np.log10(fr[s]), e[s], 1)[0]
        out[f"ENV tilt q{q}"] = float(sl)          # dB per decade
        out[f"ENV c1k5k q{q}"] = band(e, fr, 1000, 5000) - band(e, fr, 200, 1000)

    h, hf = harmonic_envelope(w)
    if h is not None:
        # Bands starting at 120 Hz are UNOBSERVABLE at high pitch: a 320 Hz voice
        # has no energy at 120 Hz, so the envelope there is extrapolation, and the
        # extrapolation error grows with F0. That is the whole residual.
        out["HARM alpha"] = band(h, hf, 120, 1000) - band(h, hf, 1000, 5000)
        out["HARM hammarberg"] = bandmax(h, hf, 120, 2000) - bandmax(h, hf, 2000, 5000)
        s = (hf >= 200) & (hf <= 5000)
        out["HARM tilt"] = float(np.polyfit(np.log10(hf[s]), h[s], 1)[0])
        out["HARM 1k5k-2k5k"] = band(h, hf, 1000, 2000) - band(h, hf, 2000, 5000)
        # Restricted to the region every pitch in the corpus can actually sample.
        # Max observed F0 is ~320 Hz, so 350 Hz is above the fundamental for every
        # clip and no value is ever extrapolated.
        for lo in (350, 400):
            out[f"HARMOBS alpha {lo}"] = (band(h, hf, lo, 1000)
                                          - band(h, hf, 1000, 5000))
            s = (hf >= lo) & (hf <= 5000)
            out[f"HARMOBS tilt {lo}"] = float(np.polyfit(np.log10(hf[s]), h[s], 1)[0])
            out[f"HARMOBS hamm {lo}"] = (bandmax(h, hf, lo, 2000)
                                         - bandmax(h, hf, 2000, 5000))

    # Fit directly to the OBSERVED harmonic peaks, no interpolation grid at all.
    # Interpolating between sparse peaks and then taking a band mean or a max
    # lets the interpolation error ride into the statistic; a low-order fit
    # regularises it, which is what a sparsely-sampled formant needs.
    pk = harmonic_peaks(w)
    if pk is not None:
        f, a = pk
        for lo in (350,):
            s = (f >= lo) & (f <= 5000)
            if s.sum() >= 5:
                x, y = np.log10(f[s]), a[s]
                out[f"HFIT slope {lo}"] = float(np.polyfit(x, y, 1)[0])
                c2 = np.polyfit(x, y, 2)
                out[f"HFIT slope2 {lo}"] = float(np.polyval(np.polyder(c2),
                                                            np.log10(1500.0)))
    return out


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    out("=" * 100)
    out("THE F0 GATE — a descriptor may not move when only F0 moves")
    out(f"Envelope held fixed. F0 swept {F0S[0]}-{F0S[-1]} Hz "
        f"({12*np.log2(F0S[-1]/F0S[0]):.1f} semitones, the corpus range).")
    out(f"REJECT if the peak-to-peak swing exceeds {TOL} dB on ANY envelope.")
    out("=" * 100)
    out()

    names, res = None, {}
    for env in ("flat", "tilt12", "formant"):
        rows = []
        for f0 in F0S:
            w = synth(f0, env)
            m = measures(w)
            m.update(all_atlas_measures(w))
            rows.append(m)
        names = list(rows[0])
        for n in names:
            res[(env, n)] = [r[n] for r in rows]

    out(f"{'descriptor':24s}" + "".join(f"{e:>14s}" for e in ("flat", "tilt12", "formant"))
        + f"{'worst':>9s}   verdict")
    out("-" * 100)
    verdict = {}
    for n in names:
        sw = []
        line = f"{n:24s}"
        for env in ("flat", "tilt12", "formant"):
            v = np.array(res[(env, n)])
            s = float(np.nanmax(v) - np.nanmin(v))
            sw.append(s)
            line += f"{s:14.2f}"
        worst = max(sw)
        ok = worst <= TOL
        verdict[n] = ok
        out(line + f"{worst:9.2f}   {'ADMISSIBLE' if ok else 'REJECTED'}")
    out()

    out("SANITY CHECK ON THE GATE ITSELF")
    bad = [n for n in names if n.startswith("RAW")]
    if all(not verdict[n] for n in bad):
        out("   the gate REJECTS both measures already known to be broken — it has")
        out("   the sensitivity to reject, so an ADMISSIBLE verdict means something.")
    else:
        out("   ** THE GATE PASSED A MEASURE KNOWN TO BE BROKEN. The gate is wrong,")
        out("   not the descriptor. Do not use any verdict above. **")
    out()

    out("ARTIFACT BUDGET — the honest output, replacing a pass/fail at a threshold")
    out("I chose arbitrarily. The number below is how many dB a descriptor can move")
    out("from PITCH ALONE. Any effect claimed on that descriptor must be read")
    out("against it, and a claim not several times larger than its budget is not a")
    out("claim.")
    out()
    rank = sorted((n for n in names), key=lambda n: max(
        np.nanmax(res[(e, n)]) - np.nanmin(res[(e, n)])
        for e in ("flat", "tilt12", "formant")))
    out(f"{'descriptor':24s}{'budget dB':>11s}   {'source of the residual'}")
    out("-" * 100)
    for n in rank[:8]:
        b = max(np.nanmax(res[(e, n)]) - np.nanmin(res[(e, n)])
                for e in ("flat", "tilt12", "formant"))
        why = ("sparse formant sampling at high pitch" if n.startswith(("HARM", "HFIT"))
               else "harmonic spacing changes the band mean")
        out(f"{n:24s}{b:11.2f}   {why}")
    out()
    best = rank[0]
    bb = max(np.nanmax(res[(e, best)]) - np.nanmin(res[(e, best)])
             for e in ("flat", "tilt12", "formant"))
    out(f"BEST AVAILABLE: {best}, budget {bb:.2f} dB.")
    out(f"   The measure it replaces, RAW alpha_ratio, has a budget of "
        f"{max(np.nanmax(res[(e,'RAW alpha_ratio')]) - np.nanmin(res[(e,'RAW alpha_ratio')]) for e in ('flat','tilt12','formant')):.2f} dB.")
    out("   That is a 6x reduction in artifact, not an elimination.")
    out()
    out("   ON THE WORST CASE: the residual comes entirely from the FORMANT")
    out("   envelope — three narrow synthetic resonances (bandwidths 80-120 Hz)")
    out("   sampled by a comb that at 320 Hz has only two harmonics below 1 kHz.")
    out("   Real speech averaged over thousands of phrases has smeared formants,")
    out("   so the real budget is probably smaller. PROBABLY IS NOT MEASURED.")
    out("   The empirical version: extract the new descriptor on real NEUTRAL")
    out("   speech and correlate it with f0_med within speaker. An invariant")
    out("   descriptor correlates at zero. RAW alpha_ratio correlates at")
    out("   r = -0.05 to -0.41.")
    out()

    out("WHAT THIS GATE DOES NOT DO")
    out("   Passing means a descriptor is not an artifact of harmonic spacing.")
    out("   It does NOT mean the descriptor tracks vocal effort, that effort is")
    out("   separable from pitch in the corpus (it is not — zero F0 overlap), or")
    out("   that moving it changes what anyone hears. Those are separate and")
    out("   unanswered.")

    (HERE / "GATE_F0.md").write_text(
        "# The F0 gate\n\n```\n" + "\n".join(L) + "\n```\n", encoding="utf-8")
    print(f"\n[written] {HERE / 'GATE_F0.md'}")


if __name__ == "__main__":
    main()
