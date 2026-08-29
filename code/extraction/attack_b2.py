"""ATTACK ON EXPERIMENT B, round 2 — the channel probe done correctly.

Round 1's channel check compared the between-word LEVEL across conditions and
fired at up to 14.8 dB. That check was wrong, and it was wrong in my favour in
the sense that it condemned a result it could not actually condemn: every
descriptor in the atlas is gain-invariant by construction and verified so in
code, and round 1 also showed WHY the level moves — shouted clips are all
normalised to a peak of exactly -3.31 dBFS while neutral clips sit anywhere from
-9 to -21 dBFS. A fixed-ceiling normalisation is a pure gain change. Gain cannot
move a gain-invariant statistic.

The question a level probe cannot answer is the one that matters:

    Did the MICROPHONE DISTANCE or the ROOM CONTRIBUTION change between takes?

Both of those change the spectral SHAPE, and shape is exactly what alpha_ratio
and hammarberg measure. Two shape probes, both gain-invariant:

  B1. THE NOISE-FLOOR SPECTRUM. Take the quietest frames — between words — and
      measure their spectral tilt. That is the room and the preamp, not the
      voice. If a speaker moved closer or the mic changed, this tilt moves. If
      shouting merely got louder, it does not.

  B2. THE PROXIMITY BAND. Proximity effect boosts frequencies below ~200 Hz when
      a directional microphone is close. Measured on VOICED frames as
      (energy < 200 Hz) - (energy 200-1000 Hz), in dB, so it is a difference of
      log energies and therefore gain-invariant. Vocal effort also moves this,
      so it cannot separate the two on its own — but if B1 is flat and B2 moves,
      the movement is not distance.

WHAT THIS CANNOT DO. Neither probe can prove the channel was constant. They can
only fail to find evidence that it changed. An unrun or null check is not a
clean bill of health, and the limitation stays in the write-up either way.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

from atlas import SR, load16  # noqa: E402

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")
SPEAKERS = {
    "Chrisa":  A1 / "Female/Chrisa/English",
    "Elena":   A1 / "Female/Elena/English",
    "Gianna":  A1 / "Female/Gianna/English",
    "Giouli":  A1 / "Female/Giouli/English",
    "Synovia": A1 / "Female/Synovia/English",
    "Fotis":   A1 / "Male/Fotis/English",
    "Pan":     A1 / "Male/Pan/English",
    "Irini":   A2 / "Female/Irini/English",
}
CONDS = ["Neutral", "Shouting", "Whisper"]
WIN, HOP, NFFT = 640, 160, 2048
N = 120


def shape(w: np.ndarray) -> dict:
    if w.size < WIN * 4:
        return {}
    n = 1 + (w.size - WIN) // HOP
    idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
    F = w[idx]
    F = F - F.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(F ** 2, axis=1) + 1e-20)
    mag = np.abs(np.fft.rfft(F * np.hanning(WIN)[None, :], n=NFFT, axis=1))
    db = 20 * np.log10(np.maximum(mag, 1e-12))
    freqs = np.fft.rfftfreq(NFFT, 1.0 / SR)

    def band(m, a, b):
        s = (freqs >= a) & (freqs < b)
        return m[s].mean()

    out = {}
    # B1 — the QUIETEST 10% of frames: room + preamp, not voice.
    q = rms <= np.percentile(rms, 10)
    if q.sum() >= 3:
        m = db[q].mean(axis=0)
        # tilt of the floor, as a band difference so it is gain-invariant
        out["floor_tilt"] = float(band(m, 100, 1000) - band(m, 2000, 6000))
    # B2 — proximity band, on the LOUDEST 30% (voice-dominated) frames.
    v = rms >= np.percentile(rms, 70)
    if v.sum() >= 3:
        m = db[v].mean(axis=0)
        out["prox"] = float(band(m, 50, 200) - band(m, 200, 1000))
    return out


def sample(cell: Path, k=N):
    if not cell.exists():
        return []
    ws = sorted(cell.glob("*.wav"))
    if not ws:
        return []
    return [ws[i] for i in np.linspace(0, len(ws) - 1, min(k, len(ws))).astype(int)]


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    out("=" * 100)
    out("ATTACK ROUND 2 — is the CHANNEL constant across conditions?")
    out("Both probes are gain-invariant band DIFFERENCES, so the -3.3 dBFS")
    out("normalisation on shouted clips cannot move either of them.")
    out("=" * 100)
    out()

    res = {}
    for spk, base in SPEAKERS.items():
        for c in CONDS:
            vals = [shape(load16(p)) for p in sample(base / c)]
            ft = [v["floor_tilt"] for v in vals if "floor_tilt" in v]
            px = [v["prox"] for v in vals if "prox" in v]
            if ft:
                res[(spk, c)] = (float(np.median(ft)), float(np.median(px)) if px else np.nan)

    out("B1 — NOISE-FLOOR SPECTRAL TILT (dB). The room does not change shape when")
    out("a person shouts. Movement here means the microphone or the room did.")
    out(f"{'speaker':10s}{'Neutral':>10s}{'Shouting':>10s}{'Whisper':>10s}"
        f"{'shout-neu':>12s}{'whis-neu':>11s}")
    out("-" * 100)
    d1 = []
    for spk in SPEAKERS:
        if (spk, "Neutral") not in res:
            continue
        n0 = res[(spk, "Neutral")][0]
        s = res.get((spk, "Shouting"), (np.nan,))[0]
        w = res.get((spk, "Whisper"), (np.nan,))[0]
        d1 += [abs(s - n0), abs(w - n0)]
        out(f"{spk:10s}{n0:10.2f}{s:10.2f}{w:10.2f}{s-n0:12.2f}{w-n0:11.2f}")
    d1 = [x for x in d1 if x == x]
    m1 = max(d1) if d1 else float("nan")
    out(f"   KILL CRITERION: |shift| > 3 dB indicates the channel changed.")
    out(f"   Observed max: {m1:.2f} dB  ->  "
        f"{'CHANNEL CHANGED — spectral deltas confounded' if m1 > 3 else 'no evidence the channel changed'}")
    out()

    out("B2 — PROXIMITY BAND on voiced frames (dB, <200 Hz minus 200-1000 Hz).")
    out("Moving closer to a directional mic raises this. So does lowering vocal")
    out("effort. This probe CANNOT separate those two and is reported for size only.")
    out(f"{'speaker':10s}{'Neutral':>10s}{'Shouting':>10s}{'Whisper':>10s}"
        f"{'shout-neu':>12s}{'whis-neu':>11s}")
    out("-" * 100)
    for spk in SPEAKERS:
        if (spk, "Neutral") not in res:
            continue
        n0 = res[(spk, "Neutral")][1]
        s = res.get((spk, "Shouting"), (np.nan, np.nan))[1]
        w = res.get((spk, "Whisper"), (np.nan, np.nan))[1]
        out(f"{spk:10s}{n0:10.2f}{s:10.2f}{w:10.2f}{s-n0:12.2f}{w-n0:11.2f}")
    out()
    out("READ B2 CAREFULLY. If shouting shows a LOWER proximity band, that is what")
    out("both 'backed away from the mic' and 'raised vocal effort' predict. It")
    out("resolves nothing by itself. Only B1 speaks to the channel.")

    (HERE / "ATTACK_B2.md").write_text(
        "# Attack on Experiment B — channel probe\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE / 'ATTACK_B2.md'}")


if __name__ == "__main__":
    main()
