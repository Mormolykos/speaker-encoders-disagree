"""
Did the emotion survive the reference clip?

Duration already showed that speaking RATE transfers. Rate is not phonation.
Whisper means devoicing and breath noise; shouting means raised F0 and strain.
This measures those directly, with deterministic DSP - no model judging a model.

Design: the 12 probe sentences are held constant and only the reference varies,
so every comparison is PAIRED. For one speaker and one sentence we have a
neutral-ref clip, a whisper-ref clip and a shouting-ref clip of the same words.
The question is whether the whisper/shouting clips move away from the neutral
clip in the SAME DIRECTION the real reference recordings do.

Features, per clip:
  rms_db          overall loudness
  voiced_frac     fraction of frames with detectable F0  (whisper -> low)
  f0_med          median F0 over voiced frames           (shouting -> high)
  centroid_hz     spectral centroid                      (whisper -> high)
  hf_ratio        energy above 4 kHz / total energy      (whisper -> high)
  tilt_db_oct     spectral tilt                          (shouting -> flatter)

Writes phonation.csv (one row per clip, references included) and prints the
paired comparison.
"""
import csv, json, sys
from pathlib import Path

import numpy as np
import librosa

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
OUT = HERE / "out"
REFS = HERE / "refs"
SR = 16000
FMIN, FMAX = 60, 500


def features(path: Path) -> dict:
    y, _ = librosa.load(str(path), sr=SR, mono=True)
    if y.size == 0:
        return {}
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.9 if np.max(np.abs(y)) > 0 else y

    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms_db = float(20 * np.log10(np.mean(rms) + 1e-9))

    f0, voiced_flag, _ = librosa.pyin(y, fmin=FMIN, fmax=FMAX, sr=SR,
                                      frame_length=1024, hop_length=256)
    voiced = np.asarray(voiced_flag, dtype=bool)
    voiced_frac = float(np.mean(voiced)) if voiced.size else 0.0
    f0v = f0[voiced & ~np.isnan(f0)] if voiced.size else np.array([])
    f0_med = float(np.median(f0v)) if f0v.size else float("nan")

    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=256))
    freqs = librosa.fft_frequencies(sr=SR, n_fft=1024)
    power = S ** 2
    total = power.sum() + 1e-12
    hf_ratio = float(power[freqs >= 4000].sum() / total)
    centroid = float(np.mean(librosa.feature.spectral_centroid(S=S, sr=SR)))

    # spectral tilt: slope of mean log-spectrum vs log-frequency, dB per octave
    band = (freqs >= 100) & (freqs <= 7000)
    logf = np.log2(freqs[band] + 1e-9)
    logp = 10 * np.log10(power[band].mean(axis=1) + 1e-12)
    tilt = float(np.polyfit(logf, logp, 1)[0])

    return {"rms_db": round(rms_db, 2), "voiced_frac": round(voiced_frac, 4),
            "f0_med": round(f0_med, 2) if f0_med == f0_med else "",
            "centroid_hz": round(centroid, 1), "hf_ratio": round(hf_ratio, 5),
            "tilt_db_oct": round(tilt, 2),
            "duration_s": round(len(y) / SR, 3)}


FEATS = ["rms_db", "voiced_frac", "f0_med", "centroid_hz", "hf_ratio", "tilt_db_oct"]


def main():
    rows = []

    print("--- reference clips (the target) ---", flush=True)
    for p in sorted(REFS.glob("*.wav")):
        f = features(p)
        speaker, emotion = p.stem.split("_", 1)
        rows.append({"kind": "reference", "id": "", "speaker": speaker,
                     "emotion": emotion, "file": p.name, **f})
        print(f"  {p.stem:20s} rms{f['rms_db']:7.1f}dB  voiced{f['voiced_frac']:6.2f}  "
              f"f0 {str(f['f0_med']):>6}  hf{f['hf_ratio']:8.4f}  tilt{f['tilt_db_oct']:7.2f}",
              flush=True)

    print("\n--- generated clips ---", flush=True)
    wavs = sorted(OUT.glob("GR-PROBE-*.wav"))
    for i, p in enumerate(wavs, 1):
        pid, ref = p.stem.split("__", 1)
        speaker, emotion = ref.split("_", 1)
        f = features(p)
        rows.append({"kind": "generated", "id": pid, "speaker": speaker,
                     "emotion": emotion, "file": p.name, **f})
        if i % 12 == 0:
            print(f"  {i}/{len(wavs)}", flush=True)

    csv_path = HERE / "phonation.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["kind", "id", "speaker", "emotion", "file",
                                           "duration_s"] + FEATS)
        w.writeheader()
        w.writerows(rows)
    print(f"\n[written] {csv_path}", flush=True)

    # ---------------- paired comparison, generated only -------------------
    gen = [r for r in rows if r["kind"] == "generated"]
    ref = {(r["speaker"], r["emotion"]): r for r in rows if r["kind"] == "reference"}

    print("\n" + "=" * 78)
    print("PAIRED: does the generated clip move the way the real reference does?")
    print("Same sentence, same speaker, only the reference changes.")
    print("=" * 78)

    for speaker in sorted({r["speaker"] for r in gen}):
        base = {r["id"]: r for r in gen if r["speaker"] == speaker and r["emotion"] == "neutral"}
        for emotion in ("whisper", "shouting"):
            arm = {r["id"]: r for r in gen if r["speaker"] == speaker and r["emotion"] == emotion}
            ids = sorted(set(base) & set(arm))
            if not ids:
                continue
            print(f"\n{speaker} : neutral -> {emotion}   (n={len(ids)} paired sentences)")
            for feat in FEATS:
                bv = np.array([float(base[i][feat]) for i in ids
                               if base[i][feat] != "" and arm[i][feat] != ""])
                av = np.array([float(arm[i][feat]) for i in ids
                               if base[i][feat] != "" and arm[i][feat] != ""])
                if bv.size == 0:
                    continue
                d = av - bv
                # how many sentences moved the SAME WAY as the mean, not how
                # many were positive - the earlier wording inverted the reading
                # for any feature whose mean delta is negative.
                consistent = int((np.sign(d) == np.sign(d.mean())).sum())
                # direction the REAL recordings move, for the same feature
                rb, ra = ref.get((speaker, "neutral")), ref.get((speaker, emotion))
                ref_delta = ""
                if rb and ra and rb[feat] != "" and ra[feat] != "":
                    rd = float(ra[feat]) - float(rb[feat])
                    ref_delta = f"{rd:+8.3f}"
                agree = ""
                if ref_delta:
                    agree = "  MATCHES" if np.sign(d.mean()) == np.sign(float(ref_delta)) else "  OPPOSITE"
                print(f"   {feat:12s} generated {d.mean():+9.3f}  "
                      f"({consistent}/{len(d)} agree)   real ref {ref_delta}{agree}")


if __name__ == "__main__":
    main()
