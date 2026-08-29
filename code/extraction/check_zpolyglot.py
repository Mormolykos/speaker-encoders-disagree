"""
Is I09 the same person as Pan?

The project records flag this as unconfirmed and warn against quoting a speaker
count until it is settled. It has to be settled BEFORE the encoder benchmark,
because if I09 is Pan then every I09-vs-Pan pair is a same-speaker
trial labelled different-speaker, which inflates every EER we compute.

The test is gross, not subtle, so ECAPA is adequate: same-speaker pairs in this
corpus score ~0.43-0.70, different-speaker pairs ~0.03.

Reads only. Writes nothing but a printed verdict.
"""
import ctypes, os, random, threading, time
from pathlib import Path

import numpy as np

import torchaudio
if not hasattr(torchaudio, "list_audio_backends"):
    torchaudio.list_audio_backends = lambda: ["soundfile"]  # type: ignore

import torch
import soundfile as sf

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")
N = 60
MIN_BYTES = 48000 * 4 * 1.5


def load16k(p: Path):
    wav, sr = sf.read(str(p), dtype="float32", always_2d=False)
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    t = torch.from_numpy(wav).float().unsqueeze(0)
    return torchaudio.functional.resample(t, sr, 16000) if sr != 16000 else t


def main():
    random.seed(20260828)
    from speechbrain.inference import SpeakerRecognition
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    enc = SpeakerRecognition.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir=str(Path(__file__).parent / "pretrained_spkrec"),
        run_opts={"device": dev})

    def embed_dir(d: Path, n=N):
        files = [f for f in sorted(d.glob("*.wav")) if f.stat().st_size > MIN_BYTES]
        random.shuffle(files)
        out = []
        for f in files[:n]:
            w = load16k(f).to(dev)
            with torch.no_grad():
                e = enc.encode_batch(w).squeeze().float().cpu()
            out.append((e / e.norm()).numpy())
        return np.asarray(out)

    # I09's English and Greek folders are EMPTY. But Pan and I09
    # overlap in nine languages, so the comparison can be LANGUAGE-MATCHED,
    # which removes the obvious confound.
    SHARED = ["French", "German", "Japanese", "Mandarin", "Norwegian",
              "Portuguese", "Russian", "Spanish", "Swedish"]

    def embed_multi(dirs, n):
        acc = []
        for d in dirs:
            if d.exists():
                got = embed_dir(d, n)
                if len(got):
                    acc.append(got)
        return np.concatenate(acc, axis=0) if acc else np.zeros((0, 192))

    cells = {
        # language-matched pair, the actual test
        "Pan/9langs/Neutral":       ([A1 / f"Male/Pan/{l}/Neutral" for l in SHARED], 10),
        "I09/9langs/Neutral": ([A2 / f"Female/I09/{l}/Neutral" for l in SHARED], 10),
        # controls, English
        "Pan/English/Neutral":      ([A1 / "Male/Pan/English/Neutral"], 60),
        "Giouli/English/Neutral":   ([A1 / "Female/Giouli/English/Neutral"], 60),
        "Fotis/English/Neutral":    ([A1 / "Male/Fotis/English/Neutral"], 60),
    }
    embs = {}
    for name, (dirs, n) in cells.items():
        e = embed_multi(dirs, n)
        if len(e) == 0:
            print(f"[miss] {name} - no audio")
            continue
        embs[name] = e
        print(f"[ok] {name:28s} n={len(e)}")

    def cmp(a, b):
        M = embs[a] @ embs[b].T
        return float(M.mean()), float(M.std())

    print("\n" + "=" * 72)
    print("Same-person pairs in this corpus score ~0.4-0.7. Different ~0.03.")
    print("=" * 72)
    pairs = [
        ("Pan/9langs/Neutral", "I09/9langs/Neutral", "THE QUESTION (language-matched)"),
        ("Pan/English/Neutral", "I09/9langs/Neutral", "the question, cross-language"),
        ("Pan/English/Neutral", "Pan/9langs/Neutral", "same person, across language <- upper ref"),
        ("Pan/English/Neutral", "Fotis/English/Neutral", "known different (M vs M) <- lower ref"),
        ("Pan/English/Neutral", "Giouli/English/Neutral", "known different (M vs F)"),
        ("I09/9langs/Neutral", "Giouli/English/Neutral", "control"),
        ("I09/9langs/Neutral", "Fotis/English/Neutral", "control"),
    ]
    for a, b, note in pairs:
        if a in embs and b in embs:
            m, s = cmp(a, b)
            print(f"  {a.split('/')[0]:10s} vs {b.split('/')[0]:10s}  "
                  f"mean {m:+.4f}  sd {s:.4f}   {note}")

    key = ("Pan/9langs/Neutral", "I09/9langs/Neutral")
    if all(k in embs for k in key):
        m, _ = cmp(*key)
        # calibrate against this corpus's own references rather than a guess
        same_ref = cmp("Pan/English/Neutral", "Pan/9langs/Neutral")[0] \
            if "Pan/English/Neutral" in embs else None
        diff_ref = cmp("Pan/English/Neutral", "Fotis/English/Neutral")[0] \
            if "Fotis/English/Neutral" in embs else None
        print(f"\n  same-person reference (Pan EN vs Pan 9langs): {same_ref}")
        print(f"  diff-person reference (Pan vs Fotis, both M) : {diff_ref}")
        if same_ref is not None and diff_ref is not None:
            mid = (same_ref + diff_ref) / 2
            print("\nVERDICT:", "SAME PERSON - merge into one identity"
                  if m > mid else "DIFFERENT PEOPLE - safe as separate identities",
                  f"  (score {m:.4f} vs midpoint {mid:.4f})")


if __name__ == "__main__":
    main()
