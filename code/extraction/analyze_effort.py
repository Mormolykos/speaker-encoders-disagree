"""
Vocal effort, measured without loudness.

Correction to analyze_phonation.py, which judged shouting by RMS. Two errors:
loudness does not define shouting (you can shout quietly), and the script
peak-normalised every clip first, so its "rms_db" was crest factor anyway.

Shouting is raised vocal effort. Its established acoustic correlates are
level-INDEPENDENT:

  f0_med        raised fundamental
  alpha_ratio   energy >1 kHz / energy <1 kHz. The standard vocal-effort
                measure. Pressed phonation puts energy in higher harmonics.
                A ratio, so gain and mic distance cancel.
  h1h2_proxy    spectral tilt across the first two harmonics. Falls when the
                glottal closure gets abrupt - i.e. pressed, not breathy.
  voiced_dur    mean length of a continuous voiced run. This is the owner's
                point: shouted vowels DRAG. Longer voiced runs = lengthened
                vowels, independent of how loud they are.
  artic_rate    voiced frames per second of audio - hyperarticulation slows
                the delivery down.
  f1_med/f2_med first two formants over voiced frames, via LPC. Vocal effort
                raises F1 and expands the vowel space.

Everything is computed on peak-normalised audio ON PURPOSE, so that no measure
below can be moved by level.
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import librosa
import scipy.signal

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
OUT = HERE / "out"
REFS = HERE / "refs"
SR = 16000
HOP = 256
FMIN, FMAX = 60, 500

FEATS = ["f0_med", "alpha_ratio", "h1h2_proxy", "voiced_dur", "artic_rate",
         "f1_med", "f2_med"]


def formants(frame, sr=SR, order=12):
    """First two formants of one voiced frame via LPC root-finding."""
    w = frame * np.hamming(len(frame))
    w = scipy.signal.lfilter([1], [1, 0.63], w)
    try:
        a = librosa.lpc(w.astype(np.float64), order=order)
    except Exception:
        return None
    r = np.roots(a)
    r = r[np.imag(r) > 0]
    if r.size == 0:
        return None
    f = np.sort(np.arctan2(np.imag(r), np.real(r)) * (sr / (2 * np.pi)))
    f = f[(f > 90) & (f < 4000)]
    return (f[0], f[1]) if f.size >= 2 else None


def features(path: Path) -> dict:
    y, _ = librosa.load(str(path), sr=SR, mono=True)
    if y.size == 0:
        return {}
    peak = np.max(np.abs(y))
    y = y / peak * 0.9 if peak > 0 else y

    f0, voiced_flag, _ = librosa.pyin(y, fmin=FMIN, fmax=FMAX, sr=SR,
                                      frame_length=1024, hop_length=HOP)
    voiced = np.asarray(voiced_flag, dtype=bool)
    f0v = f0[voiced & ~np.isnan(f0)] if voiced.size else np.array([])
    f0_med = float(np.median(f0v)) if f0v.size else np.nan

    # mean length (seconds) of a continuous voiced run -> vowel dragging
    runs, cur = [], 0
    for v in voiced:
        if v:
            cur += 1
        elif cur:
            runs.append(cur); cur = 0
    if cur:
        runs.append(cur)
    voiced_dur = float(np.mean(runs) * HOP / SR) if runs else 0.0
    artic_rate = float(voiced.sum() * HOP / SR / (len(y) / SR)) if len(y) else 0.0

    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=HOP))
    freqs = librosa.fft_frequencies(sr=SR, n_fft=1024)
    power = (S ** 2).mean(axis=1)
    lo = power[freqs < 1000].sum() + 1e-12
    hi = power[(freqs >= 1000) & (freqs < 5000)].sum() + 1e-12
    alpha_ratio = float(10 * np.log10(hi / lo))          # dB, level-independent

    # H1-H2 proxy: level at f0 minus level at 2*f0, averaged over voiced frames
    h1h2 = np.nan
    if f0v.size:
        f0m = float(np.median(f0v))
        i1 = int(np.argmin(np.abs(freqs - f0m)))
        i2 = int(np.argmin(np.abs(freqs - 2 * f0m)))
        if i2 < len(power):
            h1h2 = float(10 * np.log10((power[i1] + 1e-12) / (power[i2] + 1e-12)))

    f1s, f2s = [], []
    idx = np.where(voiced)[0]
    for i in idx[::3]:
        s = i * HOP
        fr = y[s:s + 1024]
        if fr.size < 1024:
            continue
        got = formants(fr)
        if got:
            f1s.append(got[0]); f2s.append(got[1])

    return {"f0_med": round(f0_med, 2) if f0_med == f0_med else "",
            "alpha_ratio": round(alpha_ratio, 3),
            "h1h2_proxy": round(h1h2, 3) if h1h2 == h1h2 else "",
            "voiced_dur": round(voiced_dur, 4),
            "artic_rate": round(artic_rate, 4),
            "f1_med": round(float(np.median(f1s)), 1) if f1s else "",
            "f2_med": round(float(np.median(f2s)), 1) if f2s else "",
            "duration_s": round(len(y) / SR, 3)}


def main():
    rows = []
    print("--- reference clips (the target) ---", flush=True)
    for p in sorted(REFS.glob("*.wav")):
        speaker, emotion = p.stem.split("_", 1)
        f = features(p)
        rows.append({"kind": "reference", "id": "", "speaker": speaker,
                     "emotion": emotion, "file": p.name, **f})
        print(f"  {p.stem:22s} f0 {str(f['f0_med']):>7}  alpha {f['alpha_ratio']:7.2f}  "
              f"vdur {f['voiced_dur']:.3f}  rate {f['artic_rate']:.3f}  "
              f"F1 {str(f['f1_med']):>7}", flush=True)

    print("\n--- generated ---", flush=True)
    wavs = sorted(OUT.glob("GR-PROBE-*.wav"))
    for i, p in enumerate(wavs, 1):
        pid, ref = p.stem.split("__", 1)
        speaker, emotion = ref.split("_", 1)
        rows.append({"kind": "generated", "id": pid, "speaker": speaker,
                     "emotion": emotion, "file": p.name, **features(p)})
        if i % 24 == 0:
            print(f"  {i}/{len(wavs)}", flush=True)

    csv_path = HERE / "effort.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["kind", "id", "speaker", "emotion", "file",
                                           "duration_s"] + FEATS)
        w.writeheader(); w.writerows(rows)
    print(f"\n[written] {csv_path}", flush=True)

    gen = [r for r in rows if r["kind"] == "generated"]
    ref = {(r["speaker"], r["emotion"]): r for r in rows if r["kind"] == "reference"}

    print("\n" + "=" * 82)
    print("VOCAL EFFORT, level-independent. Same sentence, only the reference changes.")
    print("=" * 82)

    for speaker in sorted({r["speaker"] for r in gen}):
        for suffix in ("", "-en"):
            base_em = "neutral" + suffix
            base = {r["id"]: r for r in gen
                    if r["speaker"] == speaker and r["emotion"] == base_em}
            if not base:
                continue
            for em in ("whisper", "shouting"):
                arm_em = em + suffix
                arm = {r["id"]: r for r in gen
                       if r["speaker"] == speaker and r["emotion"] == arm_em}
                ids = sorted(set(base) & set(arm))
                if not ids:
                    continue
                label = f"{speaker} : {base_em} -> {arm_em}"
                print(f"\n{label}   (n={len(ids)})")
                for feat in FEATS:
                    pairs = [(float(base[i][feat]), float(arm[i][feat])) for i in ids
                             if base[i][feat] != "" and arm[i][feat] != ""]
                    if not pairs:
                        continue
                    d = np.array([b - a for a, b in pairs])
                    agree = int((np.sign(d) == np.sign(d.mean())).sum())
                    rb, ra = ref.get((speaker, base_em)), ref.get((speaker, arm_em))
                    rtxt, verdict = "", ""
                    if rb and ra and rb[feat] != "" and ra[feat] != "":
                        rd = float(ra[feat]) - float(rb[feat])
                        rtxt = f"{rd:+9.3f}"
                        verdict = "  MATCHES" if np.sign(d.mean()) == np.sign(rd) else "  OPPOSITE"
                    print(f"   {feat:12s} gen {d.mean():+9.3f}  ({agree}/{len(d)} agree)"
                          f"   real {rtxt}{verdict}")


if __name__ == "__main__":
    main()
