"""
Does the generated voice stay the same person - and compared to WHAT?

The owner's objection, and it is the right one: a real voice already shifts when
it shouts. So a bare similarity number for generated shouting means nothing. It
has to be read against how far the SAME HUMAN moves between the same two states.

Four quantities, all cosine similarity on L2-normalised ECAPA embeddings:

EVERY quantity is measured the SAME way: one utterance against a neutral
centroid built from a HELD-OUT half of the real neutral clips. The first
version of this script compared HUMAN pairwise but MODEL against the centroid,
and a centroid has the noise averaged out of it - so the model scored 0.640
where the pairwise ceiling was 0.499, which is impossible. That was a flaw in
the measurement, not a property of the model. Do not reintroduce it.

  CEILING   held-out real neutral -> centroid. The best any system could score.
  HUMAN     real <emotion>        -> centroid. THE CONTROL.
            How far the actual person moves when they whisper or shout.
  FLOOR     the other speaker     -> centroid. Different people.
  MODEL     generated <arm>       -> centroid, same speaker.

The claim to test is NOT "identity degrades". It is:

    does MODEL(emotion) sit below HUMAN(emotion)?

If the model's shouting is as close to neutral as the speaker's own shouting is,
there is nothing to fix. If it sits below, the gap is the training target and
its size is the objective.

Encoder, shim and preprocessing are copied from the owner's own
`BV speaker encoder/generate_speaker_embeddings.py` so this introduces no new
variable: speechbrain/spkrec-ecapa-voxceleb, soundfile load, resample to 16 k.
"""
import argparse, csv, ctypes, json, os, random, sys, threading, time
from collections import defaultdict
from pathlib import Path

import numpy as np

# --- owner's shim: speechbrain calls torchaudio.list_audio_backends(), removed in 2.9+
import torchaudio
if not hasattr(torchaudio, "list_audio_backends"):
    def _list_audio_backends():
        try:
            import soundfile  # noqa: F401
            return ["soundfile"]
        except Exception:
            return []
    torchaudio.list_audio_backends = _list_audio_backends  # type: ignore

import torch
import soundfile as sf

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
OUT = HERE / "out"
CORPUS = Path(r"<CORPUS_DENOISED>\A1&A2&B\Dataset A1")
SPEAKERS = {"giouli": "Female/Giouli", "pan": "Male/Pan"}
EMOTIONS = ["Neutral", "Whisper", "Shouting"]
FLOOR_GB = 6.0
MIN_SEC = 1.5


class _MemStatus(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def _free_gb():
    st = _MemStatus(); st.dwLength = ctypes.sizeof(_MemStatus)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
    return st.ullAvailPhys / (1024 ** 3)


def start_memory_guard(floor_gb=FLOOR_GB):
    def watch():
        while True:
            if _free_gb() < floor_gb:
                print(f"\n!! MEMORY GUARD: {_free_gb():.1f} GB < {floor_gb} GB. Killing.", flush=True)
                os._exit(97)
            time.sleep(2)
    threading.Thread(target=watch, daemon=True).start()
    print(f"[guard] armed, floor {floor_gb} GB, currently {_free_gb():.1f} GB free", flush=True)


def load16k(path: Path):
    wav, sr = sf.read(str(path), dtype="float32", always_2d=False)
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    t = torch.from_numpy(wav).float().unsqueeze(0)
    if sr != 16000:
        t = torchaudio.functional.resample(t, orig_freq=sr, new_freq=16000)
    return t


def l2(x, eps=1e-12):
    return x / (x.norm(p=2, dim=-1, keepdim=True) + eps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-cell", type=int, default=80,
                    help="real clips sampled per speaker/emotion")
    ap.add_argument("--seed", type=int, default=20260827)
    args = ap.parse_args()

    start_memory_guard()
    random.seed(args.seed)

    from speechbrain.inference import SpeakerRecognition
    device = "cuda" if torch.cuda.is_available() else "cpu"
    spkrec = SpeakerRecognition.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir=str(HERE / "pretrained_spkrec"),
        run_opts={"device": device},
    )
    print(f"[enc] speechbrain/spkrec-ecapa-voxceleb on {device}", flush=True)

    def embed(path: Path):
        wav = load16k(path).to(device)
        if wav.shape[-1] < 16000 * 0.4:
            return None
        with torch.no_grad():
            e = spkrec.encode_batch(wav).squeeze().float().detach().cpu()
        return l2(e).numpy()

    # ---------------- real audio ----------------
    real = defaultdict(list)          # (speaker, emotion) -> [emb]
    for spk, rel in SPEAKERS.items():
        for em in EMOTIONS:
            d = CORPUS / rel / "Greek" / em
            files = sorted(d.glob("*.wav"))
            files = [f for f in files if f.stat().st_size > 16000 * 4 * MIN_SEC]
            random.shuffle(files)
            picked = files[:args.per_cell]
            for f in picked:
                e = embed(f)
                if e is not None:
                    real[(spk, em)].append(e)
            print(f"[real] {spk:7s} {em:9s} {len(real[(spk, em)]):3d} embeddings", flush=True)

    # ---------------- generated ----------------
    gen = defaultdict(list)           # (speaker, arm) -> [emb]
    for p in sorted(OUT.glob("GR-PROBE-*.wav")):
        _, ref = p.stem.split("__", 1)
        spk, arm = ref.split("_", 1)
        e = embed(p)
        if e is not None:
            gen[(spk, arm)].append(e)
    for k in sorted(gen):
        print(f"[gen ] {k[0]:7s} {k[1]:14s} {len(gen[k]):3d} embeddings", flush=True)

    def cos_matrix(A, B, same=False):
        A, B = np.asarray(A), np.asarray(B)
        M = A @ B.T
        if same:
            iu = np.triu_indices(len(A), k=1)
            return M[iu]
        return M.ravel()

    def stat(v):
        v = np.asarray(v, dtype=float)
        return (float(v.mean()), float(v.std()), float(np.percentile(v, 5)),
                float(np.percentile(v, 95)), len(v))

    rows = []
    print("\n" + "=" * 96)
    print("IDENTITY. Cosine on ECAPA, EVERY row measured against the same held-out")
    print("neutral centroid. Read MODEL against HUMAN, never against 1.0.")
    print("=" * 96)

    for spk in SPEAKERS:
        neu = real[(spk, "Neutral")]
        if len(neu) < 20:
            continue
        # half builds the centroid, half is held out to score against it
        half = len(neu) // 2
        centroid = l2(torch.from_numpy(np.mean(neu[:half], axis=0))).numpy()
        heldout = np.asarray(neu[half:])

        print(f"\n{spk}   (centroid from {half} clips, {len(heldout)} held out)")

        def against(vecs):
            return stat(np.asarray(vecs) @ centroid)

        m, s, p5, p95, n = against(heldout)
        print(f"  CEILING  held-out real neutral            "
              f"mean {m:.4f}  sd {s:.4f}  p5 {p5:.4f}  n={n}")
        rows.append(dict(speaker=spk, kind="ceiling", arm="neutral", mean=m, sd=s,
                         p5=p5, p95=p95, n=n))

        other = "pan" if spk == "giouli" else "giouli"
        if real[(other, "Neutral")]:
            m, s, p5, p95, n = against(real[(other, "Neutral")])
            print(f"  FLOOR    real {other:8s} (different person)  "
                  f"mean {m:.4f}  sd {s:.4f}  p95 {p95:.4f}  n={n}")
            rows.append(dict(speaker=spk, kind="floor", arm=other, mean=m, sd=s,
                             p5=p5, p95=p95, n=n))

        for em in ("Whisper", "Shouting"):
            if not real[(spk, em)]:
                continue
            hm, hs, hp5, hp95, hn = against(real[(spk, em)])
            print(f"  HUMAN    real {em:9s}                  "
                  f"mean {hm:.4f}  sd {hs:.4f}  p5 {hp5:.4f}  n={hn}")
            rows.append(dict(speaker=spk, kind="human", arm=em.lower(), mean=hm, sd=hs,
                             p5=hp5, p95=hp95, n=hn))

            for suffix in ("", "-en"):
                arm = em.lower() + suffix
                if not gen[(spk, arm)]:
                    continue
                gm, gs, gp5, gp95, gn = against(gen[(spk, arm)])
                delta = gm - hm
                verdict = "BELOW human" if delta < 0 else "at/above human"
                print(f"    MODEL  generated {arm:14s}       "
                      f"mean {gm:.4f}  sd {gs:.4f}  n={gn}   "
                      f"vs human {delta:+.4f}  {verdict}")
                rows.append(dict(speaker=spk, kind="model", arm=arm, mean=gm, sd=gs,
                                 p5=gp5, p95=gp95, n=gn, delta_vs_human=round(delta, 4)))

        # generated neutral: the no-emotion control, scored against CEILING
        cm = rows[[i for i, r in enumerate(rows)
                   if r["speaker"] == spk and r["kind"] == "ceiling"][0]]["mean"]
        for suffix in ("", "-en"):
            arm = "neutral" + suffix
            if not gen[(spk, arm)]:
                continue
            gm, gs, gp5, gp95, gn = against(gen[(spk, arm)])
            print(f"    MODEL  generated {arm:14s}       "
                  f"mean {gm:.4f}  sd {gs:.4f}  n={gn}   "
                  f"vs ceiling {gm - cm:+.4f}  (no-emotion control)")
            rows.append(dict(speaker=spk, kind="model", arm=arm, mean=gm, sd=gs,
                             p5=gp5, p95=gp95, n=gn, delta_vs_human=round(gm - cm, 4)))

    csv_path = HERE / "identity.csv"
    keys = ["speaker", "kind", "arm", "mean", "sd", "p5", "p95", "n", "delta_vs_human"]
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    print(f"\n[written] {csv_path}")
    print(f"[guard] {_free_gb():.1f} GB free at exit")


if __name__ == "__main__":
    main()
