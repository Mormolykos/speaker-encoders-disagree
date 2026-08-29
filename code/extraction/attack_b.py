"""ATTACK ON EXPERIMENT B. Tries to destroy the atlas, not to confirm it.

Every check here is written to make a finding FAIL. Nothing is interpreted
positively. Where a check cannot be run on existing data, it says so and stops
rather than substituting a weaker one.

The three cheapest ways the shouting result could be an artifact rather than a
fact about larynxes:

  A. CLIPPING. Shouted takes clip. Clipping is harmonic distortion, which adds
     high-frequency energy, which LOWERS alpha_ratio (low band minus high band)
     exactly the way vocal effort would. If shouted clips clip and neutral ones
     do not, the headline is distortion.

  B. CHANNEL. If the speaker moved closer or further from the microphone, or the
     engineer changed gain between takes, spectral balance moves for reasons that
     have nothing to do with phonation. Proximity effect alone boosts the low
     band. The inter-word NOISE FLOOR is a speaker-independent probe of this: the
     room does not change when a person shouts, so if the floor moves across
     conditions, the channel moved.

  C. PROCESSING. `<CORPUS>` is trimmed and spectrally denoised. A spectral
     denoiser estimates a noise floor and subtracts it; that estimate depends on
     the signal, so it can act differently on a shout than on a neutral phrase
     and MANUFACTURE a spectral-balance difference. `<CORPUS_ORIGINAL>` holds
     the un-denoised twins, so this is directly testable.

Experiment A checked C for EER and found it did not matter. That says nothing
about these descriptors, which are far more sensitive to spectral shape than a
cosine between embeddings is.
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

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")
ORIG = Path(r"<CORPUS_ORIGINAL>")
PROC_ROOT = Path("D:/")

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
N = 150


def probe(path: Path) -> dict | None:
    try:
        w, sr = sf.read(str(path), dtype="float64", always_2d=False)
    except Exception:
        return None
    if w.ndim > 1:
        w = w.mean(axis=1)
    if w.size < sr // 10:
        return None
    peak = float(np.max(np.abs(w)))
    if peak <= 0:
        return None
    # clipped = at or within half a 16-bit LSB of the observed maximum AND that
    # maximum is at or above 0.999 full scale.
    clipped = float(np.mean(np.abs(w) >= 0.999)) if peak >= 0.999 else 0.0
    n = int(0.025 * sr)
    m = (w.size // n) * n
    fr = w[:m].reshape(-1, n)
    rms = np.sqrt(np.mean(fr ** 2, axis=1) + 1e-20)
    db = 20 * np.log10(rms)
    return {"peak": peak,
            "peak_db": 20 * np.log10(peak),
            "clip_frac": clipped,
            "rms_db": float(20 * np.log10(np.sqrt(np.mean(w ** 2)))),
            # 5th percentile frame = between words = the room, not the voice
            "floor_db": float(np.percentile(db, 5)),
            "sr": sr}


def sample(cell: Path, k=N):
    if not cell.exists():
        return []
    ws = sorted(cell.glob("*.wav"))
    if not ws:
        return []
    idx = np.linspace(0, len(ws) - 1, min(k, len(ws))).astype(int)
    return [ws[i] for i in idx]


def twin(p: Path):
    try:
        return ORIG / p.relative_to(PROC_ROOT / "datasets")
    except ValueError:
        return None


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    out("=" * 104)
    out("ATTACK ON EXPERIMENT B — trying to make the shouting result fail")
    out("=" * 104)
    out()

    out("CHECK A + B — CLIPPING AND CHANNEL, on the analysed copy (D:)")
    out("peak_db at 0.0 means the clip touches full scale. clip_frac is the")
    out("fraction of SAMPLES at full scale. floor_db is the 5th-percentile frame,")
    out("i.e. between words — the ROOM, which must not change when a person shouts.")
    out()
    out(f"{'speaker':10s}{'cond':10s}{'n':>5s}{'peak_db':>9s}{'%clip>0':>9s}"
        f"{'clip_frac':>11s}{'rms_db':>9s}{'floor_db':>10s}")
    out("-" * 104)
    store = {}
    for spk, base in SPEAKERS.items():
        for c in CONDS:
            rs = [r for r in (probe(p) for p in sample(base / c)) if r]
            if not rs:
                out(f"{spk:10s}{c:10s}{'ABSENT — reported, not substituted':>60s}")
                continue
            store[(spk, c)] = rs
            pk = np.median([r["peak_db"] for r in rs])
            anyclip = 100 * np.mean([r["clip_frac"] > 0 for r in rs])
            cf = 100 * np.mean([r["clip_frac"] for r in rs])
            out(f"{spk:10s}{c:10s}{len(rs):5d}{pk:9.2f}{anyclip:9.1f}"
                f"{cf:11.4f}{np.median([r['rms_db'] for r in rs]):9.2f}"
                f"{np.median([r['floor_db'] for r in rs]):10.2f}")
    out()

    out("VERDICT A — clipping")
    worst = []
    for (spk, c), rs in store.items():
        if c == "Neutral":
            continue
        f = 100 * np.mean([r["clip_frac"] > 0 for r in rs])
        n0 = 100 * np.mean([r["clip_frac"] > 0 for r in store.get((spk, "Neutral"), [{"clip_frac": 0}])])
        worst.append((f - n0, spk, c, f, n0))
    worst.sort(reverse=True)
    for d, spk, c, f, n0 in worst[:6]:
        out(f"   {spk:10s}{c:10s} clips-at-fullscale {f:5.1f}% vs neutral {n0:5.1f}%"
            f"   excess {d:+5.1f} points")
    mx = worst[0][0] if worst else 0
    out(f"   KILL CRITERION: excess > 2.0 points would mean the spectral findings")
    out(f"   are contaminated by distortion. Observed worst excess: {mx:+.1f}")
    out(f"   -> {'CONTAMINATION POSSIBLE' if mx > 2 else 'clipping does not explain it'}")
    out()

    out("VERDICT B — channel drift, from the between-word noise floor")
    out("The room does not get louder when a person shouts. If it does here, the")
    out("gain or the microphone distance changed between takes.")
    out(f"{'speaker':10s}{'shout-neutral':>15s}{'whisper-neutral':>17s}")
    out("-" * 104)
    drift = []
    for spk in SPEAKERS:
        if (spk, "Neutral") not in store:
            continue
        n0 = np.median([r["floor_db"] for r in store[(spk, "Neutral")]])
        row = f"{spk:10s}"
        for c in ("Shouting", "Whisper"):
            if (spk, c) in store:
                d = np.median([r["floor_db"] for r in store[(spk, c)]]) - n0
                drift.append(abs(d))
                row += f"{d:>15.2f}" if c == "Shouting" else f"{d:>17.2f}"
            else:
                row += f"{'—':>15s}"
        out(row)
    md = max(drift) if drift else 0
    out(f"   KILL CRITERION: any |drift| > 3 dB means the channel is not constant")
    out(f"   across conditions. Observed max: {md:.2f} dB")
    out(f"   -> {'CHANNEL IS NOT CONSTANT — spectral deltas confounded' if md > 3 else 'channel looks stable'}")
    out()

    out("CHECK C — DOES THE DENOISER MANUFACTURE THE EFFECT?")
    out("Same clips on <CORPUS_ORIGINAL>, un-denoised, un-trimmed.")
    if not ORIG.exists():
        out(f"   {ORIG} NOT MOUNTED. This check DID NOT RUN.")
        out("   Do not record it as passed. An unrun check is not a negative result.")
    else:
        from atlas import descriptors, load16
        out(f"{'speaker':10s}{'cond':10s}{'n':>5s}"
            f"{'alpha D:':>10s}{'alpha H:':>10s}{'diff':>8s}"
            f"{'hamm D:':>10s}{'hamm H:':>10s}{'diff':>8s}")
        out("-" * 104)
        keep = {}
        for spk, base in list(SPEAKERS.items()):
            for c in CONDS:
                ps = sample(base / c, 60)
                pairs = [(p, twin(p)) for p in ps]
                pairs = [(a, b) for a, b in pairs if b and b.exists()]
                if len(pairs) < 15:
                    out(f"{spk:10s}{c:10s}{len(pairs):5d}  too few twins — reported")
                    continue
                da = [descriptors(load16(a)) for a, _ in pairs]
                db_ = [descriptors(load16(b)) for _, b in pairs]
                r = {}
                for f in ("alpha_ratio", "hammarberg"):
                    r[f] = (np.nanmean([x[f] for x in da]),
                            np.nanmean([x[f] for x in db_]))
                keep[(spk, c)] = r
                out(f"{spk:10s}{c:10s}{len(pairs):5d}"
                    f"{r['alpha_ratio'][0]:10.2f}{r['alpha_ratio'][1]:10.2f}"
                    f"{r['alpha_ratio'][0]-r['alpha_ratio'][1]:8.2f}"
                    f"{r['hammarberg'][0]:10.2f}{r['hammarberg'][1]:10.2f}"
                    f"{r['hammarberg'][0]-r['hammarberg'][1]:8.2f}")
        out()
        out("   The number that matters is the DELTA of deltas: does")
        out("   (shout - neutral) change between the processed and original copy?")
        out(f"{'speaker':10s}{'alpha D: delta':>16s}{'alpha H: delta':>16s}{'change':>10s}"
            f"{'hamm D: delta':>15s}{'hamm H: delta':>15s}{'change':>10s}")
        out("-" * 104)
        shifts = []
        for spk in SPEAKERS:
            if (spk, "Neutral") not in keep or (spk, "Shouting") not in keep:
                continue
            row = f"{spk:10s}"
            for f, w in (("alpha_ratio", 16), ("hammarberg", 15)):
                dD = keep[(spk, "Shouting")][f][0] - keep[(spk, "Neutral")][f][0]
                dH = keep[(spk, "Shouting")][f][1] - keep[(spk, "Neutral")][f][1]
                shifts.append(abs(dD - dH) / max(abs(dH), 1e-6))
                row += f"{dD:>{w}.2f}{dH:>{w}.2f}{dD-dH:>10.2f}"
            out(row)
        ms = max(shifts) if shifts else float("nan")
        out(f"   KILL CRITERION: if the delta changes by more than 25% between")
        out(f"   copies, the processing is a material confound. Worst: {ms*100:.0f}%")
        out(f"   -> {'PROCESSING IS A CONFOUND' if ms > 0.25 else 'processing does not explain it'}")

    (HERE / "ATTACK_B.md").write_text(
        "# Attack on Experiment B\n\n```\n" + "\n".join(L) + "\n```\n", encoding="utf-8")
    print(f"\n[written] {HERE / 'ATTACK_B.md'}")


if __name__ == "__main__":
    main()
