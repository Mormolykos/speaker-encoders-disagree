"""EXPERIMENT B stage 2 — the paired delta atlas. Reads atlas_features.csv only.

Protocol: PROTOCOL_B.md. Runs no model, reads no audio, adds no data.

THE DESIGN IN ONE LINE
----------------------
    delta(speaker, state, phrase) = descriptor(state clip) - descriptor(neutral clip)
                                    for the SAME speaker and the SAME phrase

Same person, same words, same session, same microphone. The only thing that
differs is the vocal state. Published emotional-speech corpora cannot do this
because they carry different emotions on different sentences.

ORDER OF OPERATIONS IS FIXED BY THE PROTOCOL
--------------------------------------------
The null band (B0) is computed and printed BEFORE any state delta is looked at.
It is the movement this corpus shows when NOTHING changes — a split-half of the
neutral condition against itself. A state delta smaller than the null band is
not a finding, whatever its p-value. Deciding that afterwards would be choosing
a yardstick to fit a result.

THE UNIT IS THE SPEAKER
-----------------------
Phrases within a speaker are not independent. Every interval resamples the 8
speakers, never the phrases, and the headline test is an exact sign test on how
many of the 8 move the same way — which assumes nothing about distributions.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

from atlas import DELTA_FEATURES as _ATLAS_DELTA  # noqa: E402
from tremor import TREMOR_FEATURES  # noqa: E402

# `trem_runs_used` / `trem_runs_dropped` are DIAGNOSTICS, not measurements of
# the voice: they count how many voiced runs the F0-tracking guard accepted and
# rejected. They are reported separately and never enter the comparison family,
# because a delta in how often the tracker failed is not a finding about fear.
TREM_DIAG = ["trem_runs_used", "trem_runs_dropped"]
DELTA_FEATURES = _ATLAS_DELTA + [f for f in TREMOR_FEATURES if f not in TREM_DIAG]

B = 20_000
SEED = 20260829
FWER = 0.05
STATES = ["Angry", "Happy", "Scared", "Shouting", "Whisper"]
DUR_TOL = 0.15          # PROTOCOL_B section 7 matched-subset re-test
# The eight HUMAN ENGLISH speakers, identical to Experiment A. Anything else in
# the table — Greek rows, synthetic voices — is out of scope for the B1 atlas.
HUMAN_EN = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
# PROTOCOL_B amendment A1: F0 is NOT MEASURABLE for whispered speech at any
# voicing threshold — the autocorrelation pins near the top of the search range,
# so `f0_med` for whisper is an estimator artifact, not a pitch. Left in, it is
# the single largest apparent effect in the whole atlas (75x the null band) and
# would have been the headline. Reported as not measurable, never as a value.
NOT_MEASURABLE = {("Whisper", f) for f in
                  ("f0_med", "f0_iqr", "f0_slope", "f0_perturb")}


def load():
    rows = list(csv.DictReader(open(HERE / "atlas_features.csv", encoding="utf-8")))
    # (speaker, condition, phrase) -> feature dict. Duplicate phrase ids inside a
    # cell are dropped rather than averaged: a phrase must identify one clip for
    # the pairing to mean anything.
    tab: dict[tuple[str, str, str], dict[str, float]] = {}
    dur: dict[tuple[str, str, str], float] = {}
    seen = set()
    dup = 0
    for r in rows:
        k = (r["speaker"], r["condition"], r["phrase"])
        if k in seen:
            dup += 1
            continue
        seen.add(k)

        def num(v):
            # A row can be short if the table is read while extraction is still
            # appending: DictReader then yields None. Treat that as missing
            # rather than crashing, which keeps the file readable mid-run.
            try:
                return float(v)
            except (TypeError, ValueError):
                return np.nan

        tab[k] = {f: num(r.get(f)) for f in DELTA_FEATURES}
        dur[k] = num(r.get("dur_sec"))
    return tab, dur, dup


def holm(p: list[float], alpha: float = FWER) -> list[bool]:
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i])
    out = [False] * m
    for rank, i in enumerate(order):
        if p[i] <= alpha / (m - rank):
            out[i] = True
        else:
            break
    return out


def boot(v: np.ndarray, rng, n=B):
    """Percentile CI and two-sided p, resampling the SPEAKERS in v.

    PROTOCOL_B amendment 2026-08-29 (third): this is the PRIMARY test. The
    pre-registered exact sign test could not fire — its best attainable p at
    n=8 is 0.0078 and Holm over 75 comparisons demands 0.00067 — so it was a
    gate with zero power. The sign count is still reported, as description.
    """
    v = v[~np.isnan(v)]
    if v.size < 3:
        return np.nan, np.nan, np.nan
    idx = rng.integers(0, v.size, size=(n, v.size))
    m = np.sort(v[idx].mean(axis=1))
    lo, hi = float(m[int(n * 0.025)]), float(m[int(n * 0.975)])
    p = min(1.0, 2 * min((1 + np.sum(m >= 0)) / (n + 1),
                         (1 + np.sum(m <= 0)) / (n + 1)))
    return lo, hi, float(p)


def main() -> None:
    L: list[str] = []

    def out(s: str = "") -> None:
        print(s, flush=True)
        L.append(s)

    tab, dur, dup = load()
    # The speaker list is FIXED, never derived from whatever happens to be in
    # the table. `atlas_features.csv` is appended to by run_atlas_tts.py with
    # Greek rows (Giouli@el, Pan@el) and SYNTHETIC rows (TTS-*). Deriving the
    # list would have pooled a text-to-speech system into the human atlas and
    # nothing would have flagged it — the same class of error as putting a
    # synthetic voice in a human impostor list.
    speakers = [s for s in HUMAN_EN if any(k[0] == s for k in tab)]
    skipped = sorted({k[0] for k in tab} - set(HUMAN_EN))
    rng = np.random.default_rng(SEED)
    if skipped:
        print(f"[scope] excluded from the human English atlas: {skipped}", flush=True)

    out("=" * 104)
    out("EXPERIMENT B — THE VOCAL-STATE ATLAS")
    out(f"{len(speakers)} speakers, same script, paired within speaker and within phrase.")
    out(f"B={B:,} speaker resamples, family-wise alpha={FWER}. "
        f"{dup} duplicate phrase ids dropped.")
    out("=" * 104)
    out()

    # ---------------- B0: the null band, computed and shown FIRST ------------
    out("B0 — THE NULL BAND. Split the NEUTRAL condition in half at random and")
    out("take the same delta between halves. This is what the corpus shows when")
    out("NOTHING changes. Any state effect below this is not a finding.")
    out()
    null: dict[str, float] = {}
    per_spk_null = defaultdict(list)
    for s in speakers:
        ph = sorted(p for (sp, c, p) in tab if sp == s and c == "Neutral")
        if len(ph) < 20:
            continue
        for _ in range(20):                       # 20 random split-halves per speaker
            pick = rng.permutation(len(ph))
            a = [ph[i] for i in pick[: len(ph) // 2]]
            b = [ph[i] for i in pick[len(ph) // 2:]]
            for f in DELTA_FEATURES:
                va = np.array([tab[(s, "Neutral", p)][f] for p in a])
                vb = np.array([tab[(s, "Neutral", p)][f] for p in b])
                per_spk_null[f].append(np.nanmean(va) - np.nanmean(vb))
    out(f"{'descriptor':16s}{'null band (95th pct of |split-half delta|)':>46s}")
    out("-" * 104)
    for f in DELTA_FEATURES:
        v = np.abs(np.array(per_spk_null[f]))
        v = v[~np.isnan(v)]
        null[f] = float(np.percentile(v, 95)) if v.size else np.nan
        out(f"{f:16s}{null[f]:46.4f}")
    out()

    # ---------------- B1: paired state deltas --------------------------------
    out("=" * 104)
    out("B1 — PAIRED STATE DELTAS. Per-speaker mean of "
        "(state clip - neutral clip), same phrase.")
    out("=" * 104)

    # Precompute the shared-phrase list ONCE per (speaker, state). Deriving it
    # inside the feature loop meant scanning the whole 65k-row table 600 times.
    by_cell: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (sp, cc, p) in tab:
        by_cell[(sp, cc)].add(p)
    shared_of = {(s, c): sorted(by_cell[(s, c)] & by_cell[(s, "Neutral")])
                 for s in speakers for c in STATES}

    pairs = defaultdict(int)
    deltas: dict[tuple[str, str], np.ndarray] = {}
    deltas_dm: dict[tuple[str, str], np.ndarray] = {}
    for c in STATES:
        for f in DELTA_FEATURES:
            per_spk, per_spk_dm = [], []
            for s in speakers:
                shared = shared_of[(s, c)]
                if not shared:
                    per_spk.append(np.nan)
                    per_spk_dm.append(np.nan)
                    continue
                d, d_dm = [], []
                for p in shared:
                    a = tab[(s, c, p)][f]
                    b = tab[(s, "Neutral", p)][f]
                    if np.isnan(a) or np.isnan(b):
                        continue
                    d.append(a - b)
                    da, db = dur[(s, c, p)], dur[(s, "Neutral", p)]
                    if db and 1 - DUR_TOL <= da / db <= 1 + DUR_TOL:
                        d_dm.append(a - b)
                pairs[(s, c)] = len(shared)
                per_spk.append(np.mean(d) if len(d) >= 10 else np.nan)
                per_spk_dm.append(np.mean(d_dm) if len(d_dm) >= 10 else np.nan)
            deltas[(c, f)] = np.array(per_spk, dtype=float)
            deltas_dm[(c, f)] = np.array(per_spk_dm, dtype=float)

    out("shared phrases per speaker and state (the paired sample size):")
    out(f"{'speaker':10s}" + "".join(f"{c[:8]:>10s}" for c in STATES))
    out("-" * 104)
    for s in speakers:
        out(f"{s:10s}" + "".join(f"{pairs[(s,c)]:10d}" for c in STATES))
    out()

    # ---------------- tests, one declared family -----------------------------
    keys = [(c, f) for c in STATES for f in DELTA_FEATURES
            if (c, f) not in NOT_MEASURABLE]
    res = {}
    for c, f in keys:
        v = deltas[(c, f)]
        vv = v[~np.isnan(v)]
        if vv.size < 3:
            res[(c, f)] = None
            continue
        k = int((vv > 0).sum())
        sign_p = binomtest(k, vv.size, 0.5).pvalue     # descriptive only now
        lo, hi, p = boot(v, rng)
        res[(c, f)] = {"mean": float(vv.mean()), "k": k, "n": vv.size,
                       "p": p, "sign_p": sign_p, "lo": lo, "hi": hi,
                       "ratio": (abs(float(vv.mean())) / null[f]
                                 if null.get(f) else np.nan)}
    valid = [k for k in keys if res[k]]
    flags = holm([res[k]["p"] for k in valid])
    surv = dict(zip(valid, flags))

    out(f"FAMILY: {len(valid)} comparisons "
        f"({len(DELTA_FEATURES)} descriptors x {len(STATES)} states), "
        f"Holm-Bonferroni at family-wise {FWER}.")
    out("PRIMARY test = bootstrap over the 8 speakers (PROTOCOL_B amendment 3;")
    out("the pre-registered sign test could not fire at n=8 and was replaced).")
    out("A row is a FINDING only if all three hold: the bootstrap survives Holm,")
    out("the CI excludes zero, AND |effect| exceeds the B0 null band.")
    out("'x null' is the effect size: how many null bands the state moves it.")
    out("'signs' is descriptive — how many of the 8 speakers move the same way.")
    out()

    n_find = 0
    for c in STATES:
        out(f"--- {c.upper()} " + "-" * (100 - len(c)))
        out(f"{'descriptor':16s}{'mean d':>9s}{'signs':>8s}{'95% CI':>20s}"
            f"{'x null':>9s}{'dur-matched':>13s}  verdict")
        def _rank(f):
            r = res.get((c, f))
            return -(r["ratio"] if r and r["ratio"] == r["ratio"] else 0)

        rows_sorted = sorted(DELTA_FEATURES, key=_rank)
        for f in rows_sorted:
            if (c, f) in NOT_MEASURABLE:
                out(f"{f:16s}{'NOT MEASURABLE for whispered speech at any voicing threshold':>75s}")
                continue
            r = res[(c, f)]
            if not r:
                out(f"{f:16s}{'':>9s}{'':>8s}{'':>20s}  too few speakers")
                continue
            dm = deltas_dm[(c, f)]
            dm = dm[~np.isnan(dm)]
            dm_mean = float(dm.mean()) if dm.size >= 3 else np.nan
            beats_null = abs(r["mean"]) > null[f] if null.get(f) == null.get(f) else False
            ci_ok = (r["lo"] > 0) or (r["hi"] < 0)
            # Three states, not two. An absent duration-matched subset is NOT a
            # reversal — shouting runs +0.80 s longer than neutral, so a +-15%
            # ratio filter can legitimately leave too few pairs to test. Calling
            # that "REVERSES" would report a check that never ran as a check that
            # failed, which is the error this project keeps having to unlearn.
            dm_ok = dm_mean == dm_mean
            reverses = dm_ok and np.sign(dm_mean) != np.sign(r["mean"])
            ok = surv.get((c, f), False) and ci_ok and beats_null
            if ok and reverses:
                v = "REVERSES on duration-matched subset — WITHDRAWN"
            elif ok and not dm_ok:
                v = "FINDING (duration-matched subset too small to check)"
                n_find += 1
            elif ok:
                v = "FINDING"
                n_find += 1
            elif surv.get((c, f), False) and ci_ok:
                v = "inside the null band — not a finding"
            else:
                v = "not established"
            out(f"{f:16s}{r['mean']:+9.3f}{r['k']:4d}/{r['n']:<3d}"
                f"[{r['lo']:+8.3f},{r['hi']:+8.3f}]{r['ratio']:9.1f}"
                f"{dm_mean:13.3f}  {v}")
        out()

    out("=" * 104)
    out(f"{n_find} findings survive all three requirements.")
    out("=" * 104)

    (HERE / "ATLAS_RESULTS.md").write_text(
        "# Experiment B — vocal-state atlas\n\n```\n" + "\n".join(L) + "\n```\n",
        encoding="utf-8")
    print(f"\n[written] {HERE / 'ATLAS_RESULTS.md'}")


if __name__ == "__main__":
    main()
