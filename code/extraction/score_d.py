"""EXPERIMENT D, STAGE 3 — score the seven arms. CPU only, cache arithmetic.

Runs only after `validate_d.py` records PASS on V0, V1, V2, V4 and V5. No model
is loaded and no audio is read: a centroid is the mean of rows already in
`emb_cache/`, and a trial score is a dot product.

    score = dot( embedding(test clip), normalise(mean(arm's enrollment rows)) )

Identical formula to `score_trials.py`, which check V1 verified bit-for-bit
against `scores.csv`.

Writes `scores_d.csv`: one row per trial in the D subset, one column per
(arm, encoder). Every arm scores the SAME trials, which is what makes the
comparison paired.
"""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

import dcore  # noqa: E402
from build_enroll_d import SPEAKERS, ARMS  # noqa: E402

dcore.arm_guard()


def main() -> None:
    v = (HERE / "VALIDATION_D.md")
    if not v.exists() or "**All hard gates pass.**" not in v.read_text(encoding="utf-8"):
        raise SystemExit("VALIDATION_D.md does not record all hard gates passing — "
                         "PROTOCOL_D section 8 blocks scoring.")

    t0 = time.time()
    panel = dcore.Panel()
    dt = [json.loads(l) for l in
          (DATA / "trials_d.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    enroll_d = json.loads((DATA / "enroll_d.json").read_text(encoding="utf-8"))
    sid = {s: i for i, s in enumerate(SPEAKERS)}
    enroll_id = np.array([sid[t["enroll_speaker"]] for t in dt])
    test_idx = np.array([panel.pos[t["clip_id"]] for t in dt])

    print(f"[in] {len(dt)} trials, {len(ARMS)} arms, {len(panel.names)} encoders", flush=True)
    cols: dict[str, np.ndarray] = {}
    for arm in ARMS:
        for enc in panel.names:
            cols[f"{arm}::{enc}"] = panel.score(enc, enroll_d[arm], SPEAKERS,
                                                enroll_id, test_idx)
        print(f"  scored {arm}", flush=True)

    base = ["enroll_speaker", "condition", "test_speaker", "label", "test_sec",
            "phrase", "phrase_clean", "clip_id"]
    with open(DATA / "scores_d.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(base + list(cols))
        for i, t in enumerate(dt):
            w.writerow([t[k] for k in base] + [f"{cols[c][i]:.9f}" for c in cols])

    print(f"[written] scores_d.csv — {len(dt)} rows x {len(cols)} arm-encoder columns "
          f"in {time.time()-t0:.0f}s, {dcore.free_gb():.1f} GB free")


if __name__ == "__main__":
    main()
