"""EXPERIMENT B — vocal-state atlas. Feature extraction. CPU only.

Protocol: PROTOCOL_B.md, frozen before this file produced a number.

WHAT THIS MEASURES
------------------
For one clip, a vector of level-independent acoustic descriptors. The experiment
then takes DIFFERENCES between a speaker's neutral clip and their clip of the
SAME PHRASE in another state, so content, speaker, session and microphone are
all held constant and the only thing that differs is the vocal state.

WHY EVERY DESCRIPTOR IS GAIN-INVARIANT, AND WHY THAT IS CHECKED IN CODE
-----------------------------------------------------------------------
Retraction 1 of this project: shouting was reported as "does not transfer" from
an RMS statistic computed after peak-normalising every clip, so the number was
crest factor, not loudness. The lesson is not "never normalise" — it is "never
let an amplitude be the measurement."

Here every clip is RMS-normalised, which is safe ONLY because no descriptor is
an amplitude. That claim is not asserted, it is tested: `_scale_invariance()`
runs at import and fails hard if any descriptor moves when the waveform is
multiplied by 0.3.

Everything is derived from ONE framewise FFT pass, so F0, voicing, HNR, the
spectral balances and the cepstral peak all agree with each other by
construction rather than by coincidence between libraries.
"""
from __future__ import annotations

import ctypes
import os
import threading
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from math import gcd
from scipy.signal import resample_poly

SR = 16000
WIN = 640          # 40 ms
HOP = 160          # 10 ms
NFFT = 2048
F0_MIN, F0_MAX = 60.0, 500.0
LAG_MIN = int(SR / F0_MAX)      # 32
LAG_MAX = int(SR / F0_MIN)      # 266
VOICE_R = 0.45                  # normalised autocorrelation peak; a RATIO
VOICE_E = 0.10                  # frame RMS relative to clip RMS; also a ratio
MIN_VOICED_FRAMES = 10

FEATURES = [
    "f0_med", "f0_iqr", "f0_slope", "f0_perturb", "amp_perturb",
    "hnr", "cpp", "h1_h2", "alpha_ratio", "hammarberg",
    "slope_0_500", "slope_500_1500",
    "voiced_frac", "voiced_run_med", "artic_rate", "dur_sec",
    # --- added 2026-08-29, AFTER passing the F0 gate ---------------------------
    # `alpha_ratio` and `hammarberg` are band means over the RAW spectrum, and
    # `gate_f0.py` measured that they can move 11.95 dB and 17.33 dB from a
    # change in pitch alone, with the spectral envelope held exactly fixed. The
    # shouting result built on them (-11.7 dB) was therefore inside its own
    # instrument's artifact and has been withdrawn.
    #
    # These two sample the envelope only AT HARMONIC PEAKS, where the peak
    # amplitude IS the envelope regardless of how far apart the harmonics sit,
    # and only ABOVE the highest fundamental in the corpus, so no value is ever
    # extrapolated into a region a high-pitched voice cannot reach. Budgets of
    # 1.92 dB and 2.03 dB. Not clean — any effect claimed on them has to be
    # several times larger than that to mean anything.
    "hb_1k2k_2k5k", "hb_400_1k",
]
# Budgets from gate_f0.py, worst case over three envelopes. Carried in code so
# no analysis can quote an effect without the artifact it sits on.
F0_ARTIFACT_BUDGET_DB = {"hb_1k2k_2k5k": 1.92, "hb_400_1k": 2.03,
                         "alpha_ratio": 11.95, "hammarberg": 17.33}
# dur_sec is a covariate, never a finding (PROTOCOL_B section 6).
DELTA_FEATURES = [f for f in FEATURES if f != "dur_sec"]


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


# --------------------------------------------------------------------------
def load16(path: str | Path) -> np.ndarray:
    """Read, mono, 16 kHz — anti-aliased.

    The first version resampled 48 kHz -> 16 kHz by linear interpolation. That
    is not just slow (it was 85% of the runtime), it ALIASES: everything above
    8 kHz folds back down into the 1-5 kHz region, which is exactly where
    `alpha_ratio` and `hammarberg` live and therefore exactly where the vocal
    effort result would have been read. Caught by profiling, not by a test.
    `resample_poly` applies the anti-alias filter and is polyphase, so it is
    both correct and roughly an order of magnitude faster.
    """
    w, sr = sf.read(str(path), dtype="float32", always_2d=False)
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != SR:
        g = gcd(int(sr), SR)
        w = resample_poly(w, SR // g, int(sr) // g)
    return np.asarray(w, dtype=np.float64)


def _frames(w: np.ndarray) -> np.ndarray:
    if len(w) < WIN:
        w = np.pad(w, (0, WIN - len(w)))
    n = 1 + (len(w) - WIN) // HOP
    idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
    return w[idx]


def _runs(mask: np.ndarray) -> list[int]:
    out, run = [], 0
    for v in mask:
        if v:
            run += 1
        elif run:
            out.append(run)
            run = 0
    if run:
        out.append(run)
    return out


def descriptors(w: np.ndarray, voice_r: float = VOICE_R) -> dict[str, float]:
    """All sixteen descriptors from one framewise pass. See PROTOCOL_B section 6.

    `voice_r` is the normalised-autocorrelation threshold that decides voicing.
    It is a DECLARED PARAMETER, not a tuned one: the atlas is run at several
    values and a conclusion that depends on it is not a conclusion. See the
    2026-08-29 amendment in PROTOCOL_B.md — the first probe showed whispered
    speech scoring 0.40 voiced at 0.45, which is spurious periodicity, so the
    sensitivity sweep is mandatory rather than optional.
    """
    out = {k: np.nan for k in FEATURES}
    out["dur_sec"] = len(w) / SR
    rms_clip = float(np.sqrt(np.mean(w ** 2)))
    if rms_clip <= 0 or len(w) < WIN:
        return out
    w = w / rms_clip                       # gain-normalise; nothing below is an amplitude

    F = _frames(w)
    F = F - F.mean(axis=1, keepdims=True)
    frms = np.sqrt(np.mean(F ** 2, axis=1))
    win = np.hanning(WIN)[None, :]
    Fw = F * win

    spec = np.fft.rfft(Fw, n=NFFT, axis=1)
    power = (spec.real ** 2 + spec.imag ** 2)
    mag = np.sqrt(power)

    # --- autocorrelation from the same FFT: F0, voicing and HNR agree ---------
    ac = np.fft.irfft(power, n=NFFT, axis=1)[:, :LAG_MAX + 1]
    zero = ac[:, :1].copy()
    zero[zero <= 0] = 1e-12
    acn = ac / zero                                     # normalised -> a ratio
    seg = acn[:, LAG_MIN:LAG_MAX + 1]
    lag = np.argmax(seg, axis=1) + LAG_MIN
    peak = seg[np.arange(len(seg)), lag - LAG_MIN]

    voiced = (peak >= voice_r) & (frms >= VOICE_E * 1.0)   # clip RMS is 1 after norm
    nv = int(voiced.sum())
    out["voiced_frac"] = float(nv / len(voiced))
    runs = _runs(voiced)
    out["voiced_run_med"] = float(np.median(runs) * HOP / SR) if runs else 0.0
    out["artic_rate"] = float(len(runs) / (len(w) / SR)) if len(w) else np.nan
    if nv < MIN_VOICED_FRAMES:
        return out                       # reported missing, never imputed (section 9.7)

    f0 = SR / lag[voiced].astype(float)
    st = 12.0 * np.log2(f0 / 100.0)                       # semitones re 100 Hz
    out["f0_med"] = float(np.median(st))
    out["f0_iqr"] = float(np.subtract(*np.percentile(st, [75, 25])))
    t = np.flatnonzero(voiced) * HOP / SR
    out["f0_slope"] = float(np.polyfit(t, st, 1)[0]) if nv >= 3 else np.nan
    out["f0_perturb"] = float(np.mean(np.abs(np.diff(st)))) if nv >= 2 else np.nan

    le = 20.0 * np.log10(np.maximum(frms[voiced], 1e-12))
    out["amp_perturb"] = float(np.mean(np.abs(np.diff(le)))) if nv >= 2 else np.nan

    r = np.clip(peak[voiced], 1e-6, 1 - 1e-6)
    out["hnr"] = float(np.mean(10.0 * np.log10(r / (1.0 - r))))

    # --- spectral balance, averaged over voiced frames only ------------------
    freqs = np.fft.rfftfreq(NFFT, 1.0 / SR)
    md = 20.0 * np.log10(np.maximum(mag[voiced], 1e-12))
    ms = md.mean(axis=0)

    def band(a, b):
        m = (freqs >= a) & (freqs < b)
        return ms[m], freqs[m]

    lo, _ = band(50, 1000)
    hi, _ = band(1000, 5000)
    out["alpha_ratio"] = float(lo.mean() - hi.mean())
    b1, _ = band(0, 2000)
    b2, _ = band(2000, 5000)
    out["hammarberg"] = float(b1.max() - b2.max())
    for name, (a, b) in {"slope_0_500": (0, 500), "slope_500_1500": (500, 1500)}.items():
        y, x = band(a, b)
        out[name] = float(np.polyfit(x, y, 1)[0]) if len(x) >= 3 else np.nan

    # --- H1-H2: harmonic amplitudes located from this frame's own F0 ---------
    h = []
    idxv = np.flatnonzero(voiced)
    for k, fi in enumerate(idxv):
        f = SR / float(lag[fi])
        a1 = _harm(md[k], freqs, f)
        a2 = _harm(md[k], freqs, 2 * f)
        if a1 is not None and a2 is not None:
            h.append(a1 - a2)
    out["h1_h2"] = float(np.mean(h)) if h else np.nan

    # --- CPP: peak prominence over the log-cepstrum regression line ----------
    cep = np.fft.irfft(np.log(np.maximum(power[voiced], 1e-20)), n=NFFT, axis=1)
    q = np.arange(NFFT)
    lo_q, hi_q = 32, 400
    pk_lo, pk_hi = LAG_MIN + 20, LAG_MAX
    # CPP is defined on the LOG magnitude of the cepstrum, in dB. The first
    # version of this regressed the raw cepstrum and produced 0.1-0.3, three
    # orders below the 5-15 dB the measure is known to occupy — a bug, caught by
    # the value being physically wrong rather than by any test.
    seg_c = 20.0 * np.log10(np.abs(cep[:, lo_q:hi_q]) + 1e-12)
    xq = q[lo_q:hi_q].astype(float)
    vals = []
    for row in seg_c:
        sl, ic = np.polyfit(xq, row, 1)
        sub = row[pk_lo - lo_q:pk_hi - lo_q]
        if sub.size == 0:
            continue
        j = int(np.argmax(sub)) + pk_lo
        vals.append(float(row[j - lo_q] - (sl * j + ic)))
    out["cpp"] = float(np.mean(vals)) if vals else np.nan

    # --- harmonic-peak envelope, the F0-gated replacement --------------------
    # Sample the envelope only where a harmonic actually is: there, the peak
    # amplitude equals the envelope whatever the spacing. Compare bands that lie
    # entirely above the corpus's highest F0, so nothing is extrapolated.
    hf, ha = [], []
    f0_med_hz = float(np.median(SR / lag[voiced].astype(float)))
    k = 1
    while k * f0_med_hz < 5200:
        fk = k * f0_med_hz
        s = (freqs >= fk - f0_med_hz / 3) & (freqs <= fk + f0_med_hz / 3)
        if s.any():
            hf.append(fk)
            ha.append(float(ms[s].max()))
        k += 1
    if len(hf) >= 6:
        hf_a, ha_a = np.asarray(hf), np.asarray(ha)
        grid = 10 ** np.linspace(np.log10(350.0), np.log10(5000.0), 200)
        env = np.interp(np.log10(grid), np.log10(hf_a), ha_a)

        def eband(a, b):
            s = (grid >= a) & (grid < b)
            return float(env[s].mean()) if s.any() else np.nan

        out["hb_1k2k_2k5k"] = eband(1000, 2000) - eband(2000, 5000)
        out["hb_400_1k"] = eband(400, 1000) - eband(1000, 5000)
    return out


def _harm(md_row: np.ndarray, freqs: np.ndarray, f: float):
    """dB magnitude at the local maximum within +-20% of frequency f."""
    m = (freqs >= f * 0.8) & (freqs <= f * 1.2)
    return float(md_row[m].max()) if m.any() else None


# --------------------------------------------------------------------------
def _scale_invariance() -> None:
    """PROTOCOL_B section 6: assert nothing, test it. Runs at import."""
    rng = np.random.default_rng(0)
    t = np.arange(int(0.9 * SR)) / SR
    # a voiced-ish test signal: harmonic stack with jitter plus noise
    f0 = 130.0 + 8.0 * np.sin(2 * np.pi * 1.7 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 12)) + 0.02 * rng.standard_normal(t.size)
    a, b = descriptors(x), descriptors(0.3 * x)
    bad = [k for k in FEATURES
           if not (np.isnan(a[k]) and np.isnan(b[k]))
           and abs(a[k] - b[k]) > 1e-9]
    if bad:
        raise AssertionError(
            "descriptors are NOT gain-invariant, which is the error that caused "
            f"retraction 1: {bad}")


_scale_invariance()


# --------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    root = Path(r"<CORPUS>\Dataset A1\Female\Chrisa\English")
    print("scale-invariance self-check: PASS", flush=True)
    wavs = {c: sorted((root / c).glob("*.wav"))[:n]
            for c in ["Neutral", "Shouting", "Whisper"]}
    audio = {c: [load16(p) for p in v] for c, v in wavs.items()}

    for vr in (0.45, 0.60, 0.75):
        print(f"\n{'='*66}\nvoicing threshold r >= {vr}")
        print(f"{'':10s}{'voiced':>9s}{'cpp':>8s}{'hnr':>8s}{'f0_med':>9s}"
              f"{'h1_h2':>8s}{'alpha':>8s}{'artic':>8s}{'ms/clip':>9s}")
        for cond, A in audio.items():
            t0 = time.time()
            rows = [descriptors(w, voice_r=vr) for w in A]
            dt = (time.time() - t0) / max(len(A), 1) * 1000
            m = {k: np.nanmean([r[k] for r in rows]) for k in FEATURES}
            print(f"{cond:10s}{m['voiced_frac']:9.3f}{m['cpp']:8.2f}"
                  f"{m['hnr']:8.2f}{m['f0_med']:9.2f}{m['h1_h2']:8.2f}"
                  f"{m['alpha_ratio']:8.2f}{m['artic_rate']:8.2f}{dt:9.1f}")
