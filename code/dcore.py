"""EXPERIMENT D — shared machinery. No experiment logic lives here.

Two jobs:

1. Load the cached embeddings and turn an enrollment list into trial scores,
   using EXACTLY the formula `score_trials.py` used for Experiment A:

       score = dot( embedding(test clip), normalise(mean(enrollment embeddings)) )

   Reproducing that formula bit-for-bit is check V1 in `PROTOCOL_D.md`; if this
   module and `scores.csv` disagree, D is not measuring with A's instrument and
   the run aborts.

2. Hand back the statistical primitives from `integrity_pass.py` WITHOUT
   re-implementing them. `integrity_pass.py` imports torch at module scope, and
   Experiment D must run on CPU with no model stack, so the four functions and
   one class are lifted out of its source by AST and executed here. The SHA-256
   of the lifted source is printed into every log, so "we used the same vertex
   bootstrap" is a checkable claim rather than a promise.

Resampling ENROLL speakers only is the scheme that cost Experiment A two claims
(intervals up to 1.58x too narrow). It is not available from this module.
"""
from __future__ import annotations

import ast
import ctypes
import hashlib
import json
import os
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
CACHE = HERE / "emb_cache"
LIFT = ["Cell", "eer_w", "pct_ci", "boot_p", "holm"]


# ---------------------------------------------------------------- memory guard
class _MEMSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def free_gb() -> float:
    st = _MEMSTATUSEX()
    st.dwLength = ctypes.sizeof(_MEMSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
    return st.ullAvailPhys / 2 ** 30


def arm_guard(floor_gb: float = 6.0) -> None:
    def watch() -> None:
        while True:
            if free_gb() < floor_gb:
                print(f"[guard] {free_gb():.2f} GB free — aborting", flush=True)
                os._exit(97)
            time.sleep(2)
    threading.Thread(target=watch, daemon=True).start()


# ---------------------------------------------------------------- lifted stats
def integrity_funcs() -> tuple[dict, str]:
    """The vertex bootstrap and Holm, lifted verbatim from integrity_pass.py."""
    src = (HERE / "integrity_pass.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    want = {n: None for n in LIFT}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in want:
            want[node.name] = ast.get_source_segment(src, node)
    missing = [k for k, v in want.items() if v is None]
    if missing:
        raise RuntimeError(f"integrity_pass.py no longer defines {missing}")
    text = "\n\n".join(want[n] for n in LIFT)
    # holm()'s signature defaults to FWER, a module constant of integrity_pass.py.
    # Lifted with its value, not re-chosen: family-wise alpha stays 0.05.
    ns: dict = {"np": np, "float": float, "int": int, "sorted": sorted, "len": len,
                "range": range, "min": min, "max": max, "abs": abs, "zip": zip,
                "FWER": 0.05}
    exec(compile(text, "<lifted from integrity_pass.py>", "exec"), ns)
    return ns, hashlib.sha256(text.encode()).hexdigest()[:16]


# ---------------------------------------------------------------- embeddings
class Panel:
    """All 14 encoders' cached embeddings, plus one shared path index."""

    def __init__(self) -> None:
        self.names = sorted(p.stem for p in CACHE.glob("*.npy"))
        self.V: dict[str, np.ndarray] = {}
        self.ok: dict[str, np.ndarray] = {}
        ref = None
        for n in self.names:
            order = json.loads((CACHE / f"{n}.paths.json").read_text(encoding="utf-8"))
            if ref is None:
                ref = order
                self.paths = order
                self.pos = {p: i for i, p in enumerate(order)}
            elif order != ref:
                raise RuntimeError(f"{n}: path map differs from {self.names[0]} — "
                                   "encoders did not see the same clips")
            self.V[n] = np.load(CACHE / f"{n}.npy")
            self.ok[n] = np.asarray(json.loads((CACHE / f"{n}.ok.json").read_text(
                encoding="utf-8")), dtype=bool)

    def centroids(self, enc: str, enroll: dict[str, list[str]],
                  speakers: list[str]) -> np.ndarray:
        """One L2-normalised centroid per speaker. Same construction as
        score_trials.py: mean over the enrollment rows that embedded, then
        normalise. Rows that failed to embed are skipped, as they were in A."""
        V, ok = self.V[enc], self.ok[enc]
        out = np.zeros((len(speakers), V.shape[1]), dtype=np.float64)
        for i, s in enumerate(speakers):
            idx = [self.pos[p] for p in enroll[s] if p in self.pos and ok[self.pos[p]]]
            if not idx:
                raise RuntimeError(f"{enc}/{s}: no usable enrollment embeddings")
            c = V[idx].mean(axis=0)
            out[i] = c / (np.linalg.norm(c) + 1e-12)
        return out

    def score(self, enc: str, enroll: dict[str, list[str]], speakers: list[str],
              enroll_id: np.ndarray, test_idx: np.ndarray) -> np.ndarray:
        C = self.centroids(enc, enroll, speakers)
        return np.einsum("ij,ij->i", self.V[enc][test_idx].astype(np.float64),
                         C[enroll_id])


# ---------------------------------------------------------------- cells
def make_cell(Cell, values: np.ndarray, is_genuine: np.ndarray,
              enroll_id: np.ndarray, test_id: np.ndarray):
    """Pre-sorted scores plus a fixed threshold grid — the structure eer_w wants.

    Mirrors integrity_pass.py: build(). The trial VALUES never change across
    bootstrap draws, only their weights do, so the sort and the grid are computed
    once and reused for all 20,000 draws.
    """
    gv = values[is_genuine]
    iv = values[~is_genuine]
    gg = enroll_id[is_genuine]
    ie = enroll_id[~is_genuine]
    it = test_id[~is_genuine]
    og, oi = np.argsort(gv, kind="stable"), np.argsort(iv, kind="stable")
    gvs, ivs = gv[og], iv[oi]
    thr = np.unique(np.concatenate([gv, iv]))
    c = Cell()
    c.gg = gg[og]
    c.ie, c.it = ie[oi], it[oi]
    c.kg = np.searchsorted(gvs, thr, side="left")
    c.ki = np.searchsorted(ivs, thr, side="left")
    c.n_gen, c.n_imp = gv.size, iv.size
    return c


def eer_exact(cell, m: np.ndarray, dyadic: bool = True) -> float:
    """`eer_w` with the reference estimator's TIE-BREAK. Found by check V2.

    `integrity_pass.py: eer_w` selects the threshold with `np.argmin(|frr-far|)`,
    which returns the FIRST index attaining the minimum gap. `spkproof`'s
    reference breaks the same tie by taking the SMALLEST EER among the tied
    thresholds. On Experiment A's 11,935 trials the two never disagreed
    (max 1e-9, integrity_pass item 0). On Experiment D's 3,616-trial subset the
    score grid is coarser, ties are common, and they disagree by up to 2.2e-4 —
    the same order as the null band D is trying to resolve.

    So D uses this function everywhere. `validate_d.py` asserts that it equals
    the reference at unit weights AND that it returns exactly what `eer_w`
    returned on Experiment A's data, so no published A number moves.
    """
    wg = m[cell.gg].astype(np.float64)
    cg = np.concatenate(([0.0], np.cumsum(wg)))
    wgt = cg[-1]
    wi = (m[cell.ie] * m[cell.it] if dyadic else m[cell.ie]).astype(np.float64)
    ci = np.concatenate(([0.0], np.cumsum(wi)))
    wit = ci[-1]
    if wgt == 0 or wit == 0:
        return float("nan")
    frr = cg[cell.kg] / wgt
    far = (wit - ci[cell.ki]) / wit
    gap = np.abs(frr - far)
    eer = 0.5 * (frr + far)
    tied = np.flatnonzero(gap == gap.min())
    return float(eer[tied[np.argmin(eer[tied])]])


def unique_draws(B: int, n_spk: int, seed: int):
    """Vertex-bootstrap draws, de-duplicated.

    Drawing 8 speakers with replacement from 8 has at most C(15,7) = 6,435
    distinct outcomes, so B = 20,000 draws contain heavy repetition. Computing
    each distinct multiplicity vector once and re-weighting is EXACT — not an
    approximation — and it is what makes 7 arms x 6 conditions x 14 encoders
    affordable on a CPU.
    """
    rng = np.random.default_rng(seed)
    M = rng.multinomial(n_spk, np.full(n_spk, 1.0 / n_spk), size=B)
    uniq, inv = np.unique(M, axis=0, return_inverse=True)
    return uniq, inv


def eer_over_draws(cell, uniq: np.ndarray, inv: np.ndarray) -> np.ndarray:
    vals = np.array([eer_exact(cell, m, True) for m in uniq])
    return vals[inv]
