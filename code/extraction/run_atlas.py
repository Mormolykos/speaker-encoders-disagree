"""EXPERIMENT B stage 1 — extract descriptors for every clip. CPU only.

Protocol: PROTOCOL_B.md. Writes ONE table, `atlas_features.csv`, and every
downstream analysis reads only that table. Same architecture as `scores.csv`,
which is what made Experiment A re-analysable without re-running anything.

WHY THERE IS A THREAD POOL
--------------------------
The first version ran serially and measured 12 ms/clip on the first cell, then
degraded to 48 ms/clip. Diagnosed live: the process held 99 MB and the machine
sat at 15% CPU, so it was blocked on reads from the D: drive, not computing.
~65,000 clips at 48 kHz is roughly 12 GB of reads. `soundfile` releases the GIL
during file I/O and numpy releases it inside the FFTs, so a thread pool recovers
most of that. This is NOT a violation of the one-job-at-a-time rule in
START_HERE: that rule protects 31 GB of RAM from two heavy PROCESSES. This is
one process holding under 200 MB.

RESUME IS PER CELL, NOT PER SPEAKER
-----------------------------------
The first version skipped a speaker already present in the table. Killing it
mid-speaker would then have left that speaker permanently missing two states
while looking complete. A cell is recorded in `atlas_done.txt` only after it is
fully written, and on restart any row belonging to an unfinished cell is
discarded. A kill is therefore always safe and never silently truncates data.
"""
from __future__ import annotations

import csv
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

from atlas import FEATURES, descriptors, load16  # noqa: E402
from tremor import TREMOR_FEATURES, tremor  # noqa: E402

# Tremor is computed here rather than inside atlas.descriptors() because
# tremor.py imports from atlas.py, and calling back the other way would be a
# circular import. The owner named tremor as the mechanism behind the fear
# condition on 2026-08-29; every existing descriptor is either per-frame
# (jitter scale) or a whole-clip average, so none of them can see a 3-12 Hz
# modulation.
ALLF = FEATURES + TREMOR_FEATURES

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")

# The eight speakers holding all six states — identical to Experiment A, so the
# two experiments describe the same people.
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
CONDITIONS = ["Neutral", "Angry", "Happy", "Scared", "Shouting", "Whisper"]
VOICE_R = 0.60          # primary; PROTOCOL_B amendment 2026-08-29 requires the sweep
WORKERS = 8
OUT = HERE / "atlas_features.csv"
DONE = HERE / "atlas_done.txt"
COLS = ["speaker", "condition", "phrase", "voice_r", "path"] + ALLF


def phrase_id(p: Path) -> str:
    return p.stem.split("_", 1)[0] if "_" in p.stem else p.stem


def load_done() -> set[tuple[str, str]]:
    if not DONE.exists():
        return set()
    out = set()
    for line in DONE.read_text(encoding="utf-8").splitlines():
        if "|" in line:
            a, b = line.split("|", 1)
            out.add((a, b))
    return out


def prune_to_done(done: set[tuple[str, str]]) -> int:
    """Drop rows from cells that never finished. A kill is then always safe."""
    if not OUT.exists():
        return 0
    rows = list(csv.DictReader(open(OUT, encoding="utf-8")))
    keep = [r for r in rows if (r["speaker"], r["condition"]) in done]
    if len(keep) != len(rows):
        with open(OUT, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            w.writeheader()
            w.writerows(keep)
    return len(rows) - len(keep)


def one(p: Path):
    try:
        w = load16(p)
        d = descriptors(w, voice_r=VOICE_R)
        d.update(tremor(w))
        return p, d
    except Exception as e:                              # reported, never silent
        print(f"   FAILED {p.name}: {e}", flush=True)
        return p, None


def main() -> None:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0     # 0 = every clip
    done = load_done()
    dropped = prune_to_done(done)
    if dropped:
        print(f"discarded {dropped} rows from cells that never finished", flush=True)

    new = not OUT.exists()
    fh = open(OUT, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=COLS)
    if new:
        w.writeheader()
    dfh = open(DONE, "a", encoding="utf-8")

    t_all = time.time()
    pool = ThreadPoolExecutor(max_workers=WORKERS)
    for spk, base in SPEAKERS.items():
        for cond in CONDITIONS:
            if (spk, cond) in done:
                print(f"{spk:10s} {cond:9s} already done — skipped", flush=True)
                continue
            cell = base / cond
            if not cell.exists():
                print(f"{spk:10s} {cond:9s} ABSENT — reported, not substituted",
                      flush=True)
                continue
            wavs = sorted(cell.glob("*.wav"))
            if limit:
                wavs = wavs[:limit]
            t0 = time.time()
            n_ok = 0
            for p, d in pool.map(one, wavs):
                if d is None:
                    continue
                row = {"speaker": spk, "condition": cond, "phrase": phrase_id(p),
                       "voice_r": VOICE_R, "path": str(p)}
                row.update({k: ("" if np.isnan(d[k]) else round(d[k], 5))
                            for k in ALLF})
                w.writerow(row)
                n_ok += 1
            fh.flush()
            dfh.write(f"{spk}|{cond}\n")
            dfh.flush()
            dt = time.time() - t0
            print(f"{spk:10s} {cond:9s} {n_ok:5d} clips  {dt:6.1f}s  "
                  f"({dt/max(n_ok,1)*1000:5.1f} ms/clip)", flush=True)
    pool.shutdown()
    fh.close()
    dfh.close()
    print(f"\n[written] {OUT}   total {time.time()-t_all:.0f}s")


if __name__ == "__main__":
    main()
