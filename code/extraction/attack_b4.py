"""ATTACK ROUND 4 — the F0 attack done properly, by MATCHING instead of modelling.

Round 3 estimated an alpha_ratio-per-semitone slope inside neutral speech and
extrapolated it to a +11 semitone excursion. That is weak: the within-neutral
correlations were r = -0.05 to -0.41, the slope is driven by prosody rather than
effort, and extrapolating a shallow slope ten times beyond its support is exactly
the kind of move this project keeps having to retract.

The strictly better test uses no model at all. The F0 distributions of neutral
and shouted speech OVERLAP — some neutral phrases are spoken high, some shouted
phrases low. So:

    within a narrow F0 bin, compare alpha_ratio between neutral and shouting

Inside a bin, F0 is held approximately constant by construction. If the
alpha_ratio gap disappears there, the finding was F0 and it dies. If the gap
survives at matched F0, F0 is not the explanation.

This is a within-speaker, within-F0-bin comparison. It cannot be rescued by
sample size: if the effect is F0, matching removes it.

WHAT IT STILL CANNOT DO
-----------------------
Matching on F0 does not match on effort, and the neutral clips that reach shouted
F0 are the loudest, most emphatic neutral clips. So a surviving gap is an
underestimate of nothing and an overestimate of nothing in particular — it is
simply the part of the gap that is not F0. It also cannot address whether
alpha_ratio matters perceptually, which no measurement in this corpus can.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

HUMAN_EN = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
BIN = 1.0          # semitones
MIN_PER_CELL = 15  # clips needed on BOTH sides of a bin for it to count


def main() -> None:
    L = []

    def out(s=""):
        print(s, flush=True)
        L.append(s)

    data = defaultdict(list)
    for r in csv.DictReader(open(HERE / "atlas_features.csv", encoding="utf-8")):
        if r["speaker"] not in HUMAN_EN:
            continue
        try:
            f0 = float(r["f0_med"])
        except (TypeError, ValueError):
            continue
        rec = {"f0": f0}
        ok = True
        for f in ("alpha_ratio", "hammarberg", "h1_h2"):
            try:
                rec[f] = float(r[f])
            except (TypeError, ValueError):
                ok = False
        if ok:
            data[(r["speaker"], r["condition"])].append(rec)

    out("=" * 100)
    out("ATTACK ROUND 4 — MATCHED-F0 COMPARISON")
    out(f"F0 bins of {BIN} semitone; a bin counts only with >= {MIN_PER_CELL}")
    out("clips in BOTH conditions. Within a bin, F0 is held constant.")
    out("=" * 100)
    out()

    for feat in ("alpha_ratio", "hammarberg"):
        out(f"--- {feat}: NEUTRAL vs SHOUTING at matched F0 " + "-" * 40)
        out(f"{'speaker':10s}{'bins':>6s}{'n neu':>8s}{'n shout':>9s}"
            f"{'raw delta':>12s}{'matched delta':>15s}{'survives':>10s}")
        out("-" * 100)
        keep = []
        for spk in HUMAN_EN:
            neu = data.get((spk, "Neutral"), [])
            sho = data.get((spk, "Shouting"), [])
            if not neu or not sho:
                out(f"{spk:10s}{'no data — reported':>50s}")
                continue
            raw = np.mean([r[feat] for r in sho]) - np.mean([r[feat] for r in neu])
            bn, bs = defaultdict(list), defaultdict(list)
            for r in neu:
                bn[int(r["f0"] // BIN)].append(r[feat])
            for r in sho:
                bs[int(r["f0"] // BIN)].append(r[feat])
            shared = [b for b in set(bn) & set(bs)
                      if len(bn[b]) >= MIN_PER_CELL and len(bs[b]) >= MIN_PER_CELL]
            if not shared:
                out(f"{spk:10s}{0:6d}{'':8s}{'':9s}{raw:12.2f}"
                    f"{'NO F0 OVERLAP — untestable':>28s}")
                continue
            # weight each bin by the smaller side, so a bin is not carried by
            # 300 neutral clips against 15 shouted ones
            w = np.array([min(len(bn[b]), len(bs[b])) for b in shared], dtype=float)
            d = np.array([np.mean(bs[b]) - np.mean(bn[b]) for b in shared])
            matched = float(np.sum(w * d) / np.sum(w))
            keep.append((raw, matched))
            out(f"{spk:10s}{len(shared):6d}"
                f"{sum(len(bn[b]) for b in shared):8d}"
                f"{sum(len(bs[b]) for b in shared):9d}"
                f"{raw:12.2f}{matched:15.2f}"
                f"{matched/raw*100 if raw else float('nan'):9.0f}%")
        if keep:
            rr = np.median([k[0] for k in keep])
            mm = np.median([k[1] for k in keep])
            out(f"   median raw {rr:.2f} dB -> median matched {mm:.2f} dB "
                f"({mm/rr*100:.0f}% survives F0 matching)")
            v = ("THE FINDING IS F0 — it dies at matched pitch" if abs(mm / rr) < 0.3 else
                 "partly F0; the surviving share must be the reported effect"
                 if abs(mm / rr) < 0.7 else
                 "F0 matching does not remove it")
            out(f"   -> {v}")
        out()

    out("=" * 100)
    out("HOW MUCH F0 OVERLAP IS THERE? If little, the matched test is thin and")
    out("its verdict is weak in BOTH directions.")
    out("=" * 100)
    out(f"{'speaker':10s}{'neutral F0 (st)':>26s}{'shouting F0 (st)':>26s}{'overlap':>12s}")
    out("-" * 100)
    for spk in HUMAN_EN:
        neu = [r["f0"] for r in data.get((spk, "Neutral"), [])]
        sho = [r["f0"] for r in data.get((spk, "Shouting"), [])]
        if not neu or not sho:
            continue
        n5, n95 = np.percentile(neu, [5, 95])
        s5, s95 = np.percentile(sho, [5, 95])
        lo, hi = max(n5, s5), min(n95, s95)
        ov = max(0.0, hi - lo)
        out(f"{spk:10s}{f'{n5:.1f} to {n95:.1f}':>26s}{f'{s5:.1f} to {s95:.1f}':>26s}"
            f"{ov:11.1f}st")

    (HERE / "ATTACK_B4.md").write_text(
        "# Attack round 4 — matched F0\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE / 'ATTACK_B4.md'}")


if __name__ == "__main__":
    main()
