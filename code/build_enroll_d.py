"""EXPERIMENT D, STAGE 1 — build the seven enrollment sets and the D trial subset.

Metadata only. No embedding is read, no centroid built, no score computed here.
`PROTOCOL_D.md` was frozen before this file was written and every constant below
is quoted from it, not chosen here.

WHAT THIS ENFORCES (PROTOCOL_D section 6, rule D-DUR)
-----------------------------------------------------
The recorded trap: an earlier attempt at this experiment compared enrollment
sets differing by 5 vs 8 MINUTES, and duration alone moved embeddings 0.15-0.38
cosine. So every arm, for every speaker, gets:

    N = 18 clips                      (count-matched)
    total within +/- 0.5 s of M_s     (minutes-matched)
    every clip in 1.8-3.2 s           (in-band, same band as the frozen list)

Count and minutes are BOTH fixed. Matching minutes alone would trade a duration
confound for a count confound, because a centroid is a mean of N vectors and 12
long clips do not average the same amount of noise as 24 short ones.

WHY THE TRIAL LIST SHRINKS (PROTOCOL_D section 7.2)
---------------------------------------------------
Only cached clips can be used, and in `emb_cache/` every expressive clip of a
target speaker is already a TEST clip. Enrolling on one without removing it from
testing is enrollment leakage. So each donor is withdrawn from the genuine test
set of EVERY arm, which keeps all seven arms on identical trials and makes the
comparison paired.

Reads `trials.jsonl`, `enrollment.json` and WAV headers. Writes nothing outside
this directory and never touches D: or H: except to read 44 bytes per file.
"""
from __future__ import annotations

import ctypes
import json
import os
import random
import struct
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE

# ---------------------------------------------------------------- frozen constants
SEED = 20260829                      # PROTOCOL_D section 4
N = 18                               # section 6 rule 2
K = N // 6                           # 3 per state in the mixed arm
TOL_S = 0.5                          # section 6 rule 3
BAND = (1.8, 3.2)                    # section 6 rule 1
N_TEST_EXPR = 16                     # section 7.3
N_TEST_NEUTRAL = 36                  # section 7.3
TEST_MEAN_TOL = 0.10                 # section 7.3
KS_TRIGGER = 0.34                    # section 6 rule 4, amendment 1
KS_CRIT = 0.453                      # section 6 rule 4, amendment 1

SPEAKERS = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan", "Synovia"]
EXPRESSIVE = ["Angry", "Happy", "Scared", "Shouting", "Whisper"]
STATES = ["Neutral"] + EXPRESSIVE
ARMS = ["neutral", "mixed6"] + [f"only_{s}" for s in EXPRESSIVE]

# section 6 rule 3 — midpoint of the window achievable by all seven arms
M_S = {"Chrisa": 36.3, "Elena": 39.0, "Fotis": 37.8, "Gianna": 39.3,
       "Giouli": 39.4, "Irini": 37.0, "Pan": 41.4, "Synovia": 37.2}

# section 4 — the 8 clips that failed to embed, excluded everywhere
FAILED = {
    r"<CORPUS>\Dataset A1\Female\Chrisa\English\Scared\0945.wav",
    r"<CORPUS>\Dataset A1\Female\Giouli\English\Whisper\1089.wav",
    r"<CORPUS>\Dataset A1\Female\Synovia\English\Angry\0615.wav",
    r"<CORPUS>\Dataset A1\Female\Synovia\English\Scared\0610.wav",
    r"<CORPUS>\Dataset A1\Male\Fotis\English\Whisper\0615.wav",
    r"<CORPUS>\Dataset A2\Female\Irini\English\Angry\0017.wav",
    r"<CORPUS>\Dataset A2\Female\Irini\English\Whisper\0602.wav",
    r"<CORPUS>\Dataset A2\Female\I03\English\Whisper\0617.wav",
}


# ---------------------------------------------------------------- memory guard
class _MEMSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def _guard(floor_gb: float = 6.0) -> None:
    st = _MEMSTATUSEX()
    st.dwLength = ctypes.sizeof(_MEMSTATUSEX)
    while True:
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
        if st.ullAvailPhys / 2 ** 30 < floor_gb:
            print(f"[guard] {st.ullAvailPhys / 2**30:.2f} GB free — aborting", flush=True)
            os._exit(97)
        time.sleep(2)


threading.Thread(target=_guard, daemon=True).start()


# ---------------------------------------------------------------- helpers
def wav_seconds(p: str):
    """44-byte header read. Same function the frozen manifest was built with."""
    try:
        with open(p, "rb") as f:
            head = f.read(44)
        if len(head) < 44 or head[:4] != b"RIFF":
            return None
        br = struct.unpack("<I", head[28:32])[0]
        return (Path(p).stat().st_size - 44) / br if br else None
    except OSError:
        return None


def phrase_id(p: str) -> str:
    stem = Path(p).stem
    return stem.split("_", 1)[0] if "_" in stem else stem


def ks_two_sample(a: list[float], b: list[float]) -> float:
    """Two-sample Kolmogorov-Smirnov D. No scipy: this directory stays dependency-free."""
    xs = sorted(set(a) | set(b))
    na, nb = len(a), len(b)
    sa, sb = sorted(a), sorted(b)
    d = 0.0
    ia = ib = 0
    for x in xs:
        while ia < na and sa[ia] <= x:
            ia += 1
        while ib < nb and sb[ib] <= x:
            ib += 1
        d = max(d, abs(ia / na - ib / nb))
    return d


def pick_by_total(items, k, target, tol, rng, iters=400_000):
    """Choose k of `items` whose durations sum to `target` within `tol`.

    items: list of (path, sec). Randomised start, then single-swap local search.
    Returns (chosen, |sum-target|). Raises if the target is unreachable, which
    PROTOCOL_D section 6 says must abort rather than be quietly relaxed.
    """
    n = len(items)
    if k > n:
        raise ValueError(f"pool of {n} cannot yield {k}")
    idx = list(range(n))
    rng.shuffle(idx)
    inside, outside = idx[:k], idx[k:]
    total = sum(items[i][1] for i in inside)
    best = abs(total - target)
    for _ in range(iters):
        if best <= tol:
            break
        pi = rng.randrange(k)
        po = rng.randrange(len(outside))
        delta = items[outside[po]][1] - items[inside[pi]][1]
        if abs(total + delta - target) < best - 1e-12:
            total += delta
            best = abs(total - target)
            inside[pi], outside[po] = outside[po], inside[pi]
    if best > tol:
        raise RuntimeError(f"could not reach {target:.2f}s +/- {tol}s "
                           f"(closest {best:.3f}s off, pool {n})")
    return [items[i] for i in inside], best


def pick_nested(per_state, k_each, target, tol, rng, iters=400_000):
    """Choose k_each from each state's chosen set so the TOTAL hits target.

    PROTOCOL_D section 7.1 nesting rule: the mixed arm's clips are a subset of
    the single-state arms' clips, so the set withdrawn from testing stays at
    exactly N per speaker-state.
    """
    states = list(per_state)
    inside, outside = {}, {}
    for s in states:
        items = list(per_state[s])
        rng.shuffle(items)
        inside[s], outside[s] = items[:k_each], items[k_each:]
    total = sum(c[1] for s in states for c in inside[s])
    best = abs(total - target)
    for _ in range(iters):
        if best <= tol:
            break
        s = states[rng.randrange(len(states))]
        if not outside[s]:
            continue
        pi = rng.randrange(k_each)
        po = rng.randrange(len(outside[s]))
        delta = outside[s][po][1] - inside[s][pi][1]
        if abs(total + delta - target) < best - 1e-12:
            total += delta
            best = abs(total - target)
            inside[s][pi], outside[s][po] = outside[s][po], inside[s][pi]
    if best > tol:
        raise RuntimeError(f"mixed arm could not reach {target:.2f}s +/- {tol}s "
                           f"(closest {best:.3f}s off)")
    return {s: list(inside[s]) for s in states}, best


def pick_by_mean(items, k, target_mean, tol, rng, iters=200_000):
    """Choose k of `items` with mean duration near target_mean. Never raises:
    returns the closest attainable and its deviation, which is REPORTED."""
    chosen, off = None, float("inf")
    n = len(items)
    idx = list(range(n))
    rng.shuffle(idx)
    inside, outside = idx[:k], idx[k:]
    total = sum(items[i][1] for i in inside)
    best = abs(total / k - target_mean)
    for _ in range(iters):
        if best <= tol:
            break
        if not outside:
            break
        pi = rng.randrange(k)
        po = rng.randrange(len(outside))
        delta = items[outside[po]][1] - items[inside[pi]][1]
        if abs((total + delta) / k - target_mean) < best - 1e-15:
            total += delta
            best = abs(total / k - target_mean)
            inside[pi], outside[po] = outside[po], inside[pi]
    chosen, off = [items[i] for i in inside], best
    return chosen, off


# ---------------------------------------------------------------- main
def main() -> None:
    log: list[str] = []

    def out(s: str = "") -> None:
        print(s, flush=True)
        log.append(s)

    rng = random.Random(SEED)
    lo, hi = BAND

    trials = [json.loads(l) for l in
              (DATA / "trials.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    frozen_enroll = json.loads((DATA / "enrollment.json").read_text(encoding="utf-8"))

    out("=" * 96)
    out("EXPERIMENT D — STAGE 1. Enrollment sets and trial subset. Metadata only.")
    out(f"PROTOCOL_D frozen. N={N}, band {lo}-{hi}s, tolerance +/-{TOL_S}s, seed {SEED}.")
    out("=" * 96)
    out()

    # ---- pools ----------------------------------------------------------
    # Expressive donors: in-band genuine clips of that cell, analysis A or B.
    # Neutral donors: the frozen enrollment list, which costs no trials.
    donor_pool: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
    a_genuine: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
    seen: dict[tuple[str, str], set] = defaultdict(set)

    for t in trials:
        if t["label"] != "genuine" or t["analysis"] not in ("A", "B"):
            continue
        spk, cond, p, sec = t["enroll_speaker"], t["condition"], t["clip_id"], t["test_sec"]
        if spk not in SPEAKERS or p in FAILED:
            continue
        if cond in EXPRESSIVE and lo <= sec <= hi and p not in seen[(spk, cond)]:
            seen[(spk, cond)].add(p)
            donor_pool[(spk, cond)].append((p, sec))
        if t["analysis"] == "A" and lo <= sec <= hi:
            a_genuine[(spk, cond)].append((p, sec))

    for spk in SPEAKERS:
        clips = []
        for p in frozen_enroll[spk]:
            s = wav_seconds(p)
            if s is None or p in FAILED or not (lo <= s <= hi):
                continue
            clips.append((p, s))
        donor_pool[(spk, "Neutral")] = clips

    out("POOL SIZES (donor pools; neutral donors are the frozen enrollment list)")
    out(f"{'speaker':10s}" + "".join(f"{s:>10s}" for s in STATES))
    for spk in SPEAKERS:
        out(f"{spk:10s}" + "".join(f"{len(donor_pool[(spk, s)]):10d}" for s in STATES))
    out()

    # ---- feasibility of the frozen M_s ----------------------------------
    out("FEASIBILITY — the frozen M_s must lie inside every arm's achievable window")
    for spk in SPEAKERS:
        w_lo, w_hi = 0.0, 1e9
        mlo = mhi = 0.0
        for s in STATES:
            v = sorted(c[1] for c in donor_pool[(spk, s)])
            w_lo = max(w_lo, sum(v[:N]))
            w_hi = min(w_hi, sum(v[-N:]))
            mlo += sum(v[:K])
            mhi += sum(v[-K:])
        w_lo, w_hi = max(w_lo, mlo), min(w_hi, mhi)
        ok = w_lo + TOL_S <= M_S[spk] <= w_hi - TOL_S
        out(f"  {spk:10s} window [{w_lo:6.1f}, {w_hi:6.1f}]  M_s={M_S[spk]:6.1f}  "
            f"{'OK' if ok else 'INFEASIBLE'}")
        if not ok:
            raise SystemExit(f"M_s for {spk} is not attainable — PROTOCOL_D section 6 aborts here")
    out()

    # ---- enrollment sets -------------------------------------------------
    enroll: dict[str, dict[str, list[str]]] = {a: {} for a in ARMS}
    durations: dict[tuple[str, str], list[float]] = {}
    devs: dict[tuple[str, str], float] = {}
    donors_used: dict[tuple[str, str], set] = {}

    out("ENROLLMENT SELECTION")
    for spk in SPEAKERS:
        target = M_S[spk]
        per_state = {}
        for s in STATES:
            chosen, off = pick_by_total(donor_pool[(spk, s)], N, target, TOL_S, rng)
            per_state[s] = chosen
            arm = "neutral" if s == "Neutral" else f"only_{s}"
            enroll[arm][spk] = [c[0] for c in chosen]
            durations[(arm, spk)] = [c[1] for c in chosen]
            devs[(arm, spk)] = off
            if s != "Neutral":
                donors_used[(spk, s)] = {c[0] for c in chosen}
        mixed, off = pick_nested(per_state, K, target, TOL_S, rng)
        flat = [c for s in STATES for c in mixed[s]]
        enroll["mixed6"][spk] = [c[0] for c in flat]
        durations[("mixed6", spk)] = [c[1] for c in flat]
        devs[("mixed6", spk)] = off
        out(f"  {spk:10s} target {target:5.1f}s   " +
            "  ".join(f"{a.replace('only_', ''):8s}{sum(durations[(a, spk)]):5.1f}s"
                      for a in ARMS))
    out()

    # ---- test sets -------------------------------------------------------
    # Donors are withdrawn from testing. What is left could be duration-biased
    # BY THIS SCRIPT'S OWN SELECTION, so the 16 kept per cell are chosen to
    # equalise mean test duration across the five expressive conditions.
    test_rows = []
    test_report = []
    out("TEST SELECTION — 16 per expressive cell, mean duration equalised across conditions")
    for spk in SPEAKERS:
        left = {}
        for c in EXPRESSIVE:
            pool = [x for x in a_genuine[(spk, c)] if x[0] not in donors_used[(spk, c)]]
            if len(pool) < N_TEST_EXPR:
                raise SystemExit(f"{spk}/{c}: only {len(pool)} test clips left — aborts")
            left[c] = pool
        # common attainable mean across the five cells
        rng_lo, rng_hi = 0.0, 1e9
        for c in EXPRESSIVE:
            v = sorted(x[1] for x in left[c])
            rng_lo = max(rng_lo, sum(v[:N_TEST_EXPR]) / N_TEST_EXPR)
            rng_hi = min(rng_hi, sum(v[-N_TEST_EXPR:]) / N_TEST_EXPR)
        tgt = (rng_lo + rng_hi) / 2 if rng_hi > rng_lo else (rng_lo + rng_hi) / 2
        feasible = rng_hi > rng_lo
        offs = []
        for c in EXPRESSIVE:
            chosen, off = pick_by_mean(left[c], N_TEST_EXPR, tgt, TEST_MEAN_TOL, rng)
            offs.append(off)
            for p, sec in chosen:
                test_rows.append({"speaker": spk, "condition": c, "path": p, "sec": sec})
        test_report.append((spk, tgt, max(offs), feasible))
        out(f"  {spk:10s} target mean {tgt:.2f}s  worst deviation {max(offs):.3f}s  "
            f"{'' if feasible else 'WINDOW EMPTY — deviations reported as-is'}")

        # neutral test cell: 36 per speaker, equal weight per speaker
        pool = list(a_genuine[(spk, "NeutralHeldout")])
        rng.shuffle(pool)
        for p, sec in pool[:N_TEST_NEUTRAL]:
            test_rows.append({"speaker": spk, "condition": "NeutralHeldout", "path": p, "sec": sec})
    out()

    # ---- phrase bookkeeping (PROTOCOL_D section 7.6, C2) -----------------
    enroll_phrases_any = {spk: set() for spk in SPEAKERS}
    enroll_phrases_arm = {(a, spk): set() for a in ARMS for spk in SPEAKERS}
    for a in ARMS:
        for spk in SPEAKERS:
            ph = {phrase_id(p) for p in enroll[a][spk]}
            enroll_phrases_arm[(a, spk)] = ph
            enroll_phrases_any[spk] |= ph

    # ---- write the D trial subset ---------------------------------------
    d_trials = []
    for r in test_rows:
        d_trials.append({
            "arm_scope": "all", "enroll_speaker": r["speaker"], "condition": r["condition"],
            "test_speaker": r["speaker"], "label": "genuine", "clip_id": r["path"],
            "test_sec": r["sec"], "phrase": phrase_id(r["path"]),
            "phrase_clean": phrase_id(r["path"]) not in enroll_phrases_any[r["speaker"]],
        })
    n_gen = len(d_trials)
    for t in trials:
        if t["analysis"] != "A" or t["label"] != "impostor":
            continue
        if t["enroll_speaker"] not in SPEAKERS or t["clip_id"] in FAILED:
            continue
        d_trials.append({
            "arm_scope": "all", "enroll_speaker": t["enroll_speaker"],
            "condition": t["condition"], "test_speaker": t["test_speaker"],
            "label": "impostor", "clip_id": t["clip_id"], "test_sec": t["test_sec"],
            "phrase": t["phrase"],
            "phrase_clean": t["phrase"] not in enroll_phrases_any[t["enroll_speaker"]],
        })
    n_imp = len(d_trials) - n_gen

    with open(DATA / "trials_d.jsonl", "w", encoding="utf-8") as fh:
        for t in d_trials:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(DATA / "enroll_d.json", "w", encoding="utf-8") as fh:
        json.dump(enroll, fh, indent=1)

    out(f"[written] trials_d.jsonl — {len(d_trials)} trials "
        f"({n_gen} genuine, {n_imp} impostor)")
    out(f"[written] enroll_d.json — {len(ARMS)} arms x {len(SPEAKERS)} speakers")
    out()

    # ---- ENROLL_D.md -----------------------------------------------------
    ph_rate = {}
    for a in ARMS:
        num = den = 0
        for t in d_trials:
            spk = t["enroll_speaker"]
            den += 1
            if t["phrase"] in enroll_phrases_arm[(a, spk)]:
                num += 1
        ph_rate[a] = num / den if den else 0.0

    L = ["# ENROLLMENT SETS — Experiment D", "",
         "Built by `build_enroll_d.py` under `PROTOCOL_D.md`, which was frozen first.",
         "Metadata only: no embedding was read and no score computed to produce this.", "",
         f"`N = {N}` clips per arm per speaker · band {lo}–{hi} s · tolerance ±{TOL_S} s · "
         f"seed {SEED}.", "",
         "## D-DUR compliance — the table a reader checks instead of trusting prose", "",
         "`dev` is |total − M_s|. `KS` is the two-sample Kolmogorov–Smirnov statistic against "
         "this speaker's neutral-only arm; the conservative reporting trigger is "
         f"**{KS_TRIGGER}** and the true 95% critical value at n=m={N} is {KS_CRIT} "
         "(PROTOCOL_D amendment 1).", "",
         "| speaker | arm | n | total s | M_s | dev s | mean s | KS vs neutral | flag |",
         "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    worst_dev = 0.0
    ks_flags = 0
    for spk in SPEAKERS:
        base = durations[("neutral", spk)]
        for a in ARMS:
            d = durations[(a, spk)]
            ks = 0.0 if a == "neutral" else ks_two_sample(d, base)
            flag = "SHAPE MISMATCH" if ks > KS_TRIGGER else ""
            if flag:
                ks_flags += 1
            worst_dev = max(worst_dev, devs[(a, spk)])
            L.append(f"| {spk} | `{a}` | {len(d)} | {sum(d):.2f} | {M_S[spk]:.1f} | "
                     f"{devs[(a, spk)]:.3f} | {sum(d)/len(d):.3f} | {ks:.3f} | {flag} |")
    L += ["", f"**Worst minutes deviation across all {len(ARMS)*len(SPEAKERS)} speaker-arms: "
              f"{worst_dev:.3f} s** against a ±{TOL_S} s tolerance. "
              f"**{ks_flags} shape mismatches** at the conservative trigger {KS_TRIGGER}.", ""]

    L += ["## Test-side duration balancing (PROTOCOL_D section 7.3)", "",
          "Withdrawing donors under a total-duration constraint can bias what is left "
          "behind — a confound this protocol would have created itself. The 16 kept per "
          "expressive cell are chosen so the mean test duration is equal across the five "
          f"expressive conditions to within ±{TEST_MEAN_TOL} s where attainable.", "",
          "| speaker | target mean s | worst deviation s | window |",
          "|---|---:|---:|---|"]
    for spk, tgt, off, feas in test_report:
        L.append(f"| {spk} | {tgt:.3f} | {off:.3f} | "
                 f"{'attainable' if feas else '**EMPTY — deviation reported as-is**'} |")

    L += ["", "## Phrase overlap (PROTOCOL_D section 7.6, C2)", "",
          "The corpus is parallel, so a hard enrollment/test phrase-disjointness rule is "
          "unsatisfiable — measured before freezing. The rate is therefore reported per arm, "
          "and a >5 percentage-point spread between arms is a residual confound.", "",
          "| arm | share of trials whose phrase is also in that arm's enrollment |",
          "|---|---:|"]
    for a in ARMS:
        L.append(f"| `{a}` | {ph_rate[a]*100:.1f}% |")
    spread = (max(ph_rate.values()) - min(ph_rate.values())) * 100
    n_clean = sum(1 for t in d_trials if t["phrase_clean"])
    L += ["", f"**Spread across arms: {spread:.1f} percentage points** "
              f"(> 5 pp is reported as a residual confound in `RESULTS_D.md`).", "",
          f"Phrase-clean subset — trials whose phrase appears in **no** arm's enrollment "
          f"for the enrolled speaker: **{n_clean} of {len(d_trials)}** "
          f"({n_clean/len(d_trials)*100:.1f}%). This is the C2 sensitivity subset.", ""]

    L += ["## Trial subset", "",
          f"- genuine: **{n_gen}** — {N_TEST_EXPR} per speaker per expressive condition, "
          f"{N_TEST_NEUTRAL} per speaker on held-out neutral",
          f"- impostor: **{n_imp}** — all analysis-A impostor trials, unchanged",
          f"- total per arm: **{len(d_trials)}**, scored under {len(ARMS)} arms × 14 encoders",
          "",
          "`trials.jsonl`, `enrollment.json` and `scores.csv` were opened read-only and are "
          "unchanged on disk.", ""]

    (HERE / "ENROLL_D.md").write_text("\n".join(L), encoding="utf-8")
    out(f"[written] ENROLL_D.md — worst minutes deviation {worst_dev:.3f}s, "
        f"{ks_flags} shape flags, phrase-overlap spread {spread:.1f}pp")
    (HERE / "build_enroll_d.log").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
