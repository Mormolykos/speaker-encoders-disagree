"""
STAGE 2 - score the frozen trials with every encoder. Inference only.

Every encoder sees EXACTLY the same trial list, the same audio, loaded by the
same code path. Nothing here selects, filters or reweights anything: the
manifest was frozen by build_trials.py before any model was loaded.

Efficiency, not method: trials share audio files heavily (one enrollment clip
appears in many trials), so each UNIQUE path is embedded once per encoder and
cached to .npy. Re-running analysis costs nothing after the first pass.

What is computed per trial:

    score = cosine( embedding(test clip), centroid(enrollment of enroll_speaker) )

Enrollment centroids come only from held-out NEUTRAL clips, identical across
encoders. Cosine here is a raw score; it is NOT the comparison. EER, d-prime
and bootstrap CIs are computed in analyze_trials.py, because cosine scales are
not comparable between encoders.

The preprocessing arm re-scores the same trials using the un-denoised twin on
<CORPUS_ORIGINAL> where one exists. Originals are never written to.
"""
import argparse, ctypes, json, os, sys, threading, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
CACHE = HERE / "emb_cache"
FLOOR_GB = 6.0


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


def guard(floor=FLOOR_GB):
    def watch():
        while True:
            if _free_gb() < floor:
                print(f"\n!! MEMORY GUARD: {_free_gb():.1f} GB < {floor} GB. Killing.", flush=True)
                os._exit(97)
            time.sleep(2)
    threading.Thread(target=watch, daemon=True).start()
    print(f"[guard] armed, floor {floor} GB, {_free_gb():.1f} GB free", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--encoders", nargs="*", default=None)
    ap.add_argument("--no-orig", action="store_true", help="skip the preprocessing arm")
    args = ap.parse_args()

    guard()
    sys.path.insert(0, str(HERE))
    import encoders as E

    trials = [json.loads(l) for l in (DATA / "trials.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    enroll = json.loads((DATA / "enrollment.json").read_text(encoding="utf-8"))
    print(f"[in] {len(trials)} trials, {len(enroll)} enrolled speakers", flush=True)

    # every unique file this run will ever need
    paths = set()
    for v in enroll.values():
        paths.update(v)
    for t in trials:
        paths.add(t["clip_id"])
        if not args.no_orig and t.get("orig_path"):
            paths.add(t["orig_path"])
    paths = sorted(paths)
    print(f"[in] {len(paths)} unique audio files "
          f"({len(trials)*1.0/max(len(paths),1):.1f} trials per file)", flush=True)

    CACHE.mkdir(exist_ok=True)
    names = args.encoders or E.ALL

    for enc_name in names:
        npy = CACHE / f"{enc_name}.npy"
        idx = CACHE / f"{enc_name}.paths.json"
        if npy.exists() and idx.exists():
            known = json.loads(idx.read_text(encoding="utf-8"))
            if known == paths:
                print(f"[cache] {enc_name}: hit, {len(paths)} embeddings", flush=True)
                continue
        try:
            enc = E.build(enc_name)
        except Exception as ex:
            print(f"[skip] {enc_name}: {type(ex).__name__}: {ex}", flush=True)
            continue
        t0 = time.time()
        vecs, ok = [], []
        for i, p in enumerate(paths, 1):
            try:
                e = enc.embed(p)
            except Exception:
                e = None
            vecs.append(e if e is not None else np.zeros(enc.meta["dim"], dtype=np.float32))
            ok.append(e is not None)
            if i % 500 == 0:
                el = time.time() - t0
                print(f"  {enc_name}: {i}/{len(paths)}  {el:.0f}s  "
                      f"eta {el/i*(len(paths)-i):.0f}s  free {_free_gb():.1f} GB", flush=True)
        np.save(npy, np.asarray(vecs, dtype=np.float32))
        idx.write_text(json.dumps(paths), encoding="utf-8")
        (CACHE / f"{enc_name}.ok.json").write_text(json.dumps(ok), encoding="utf-8")
        print(f"[done] {enc_name}: {sum(ok)}/{len(paths)} embedded in {time.time()-t0:.0f}s",
              flush=True)

    # ---------------- score ----------------
    import csv
    have = [n for n in names if (CACHE / f"{n}.npy").exists()]
    if not have:
        print("no embeddings, nothing to score"); return

    tables = {}
    for n in have:
        v = np.load(CACHE / f"{n}.npy")
        order = json.loads((CACHE / f"{n}.paths.json").read_text(encoding="utf-8"))
        okf = json.loads((CACHE / f"{n}.ok.json").read_text(encoding="utf-8"))
        tables[n] = ({p: i for i, p in enumerate(order)}, v, okf)

    rows = []
    for t in trials:
        row = {k: t.get(k) for k in
               ("analysis", "enroll_speaker", "condition", "test_speaker", "label",
                "clip_id", "test_sec", "phrase", "sec_delta", "neutral_sec")}
        for n in have:
            pos, V, okf = tables[n]
            ecl = enroll.get(t["enroll_speaker"], [])
            ei = [pos[p] for p in ecl if p in pos and okf[pos[p]]]
            ti = pos.get(t["clip_id"])
            if not ei or ti is None or not okf[ti]:
                row[n] = ""
                row[n + "_orig"] = ""
                continue
            c = V[ei].mean(axis=0)
            c = c / (np.linalg.norm(c) + 1e-12)
            row[n] = round(float(V[ti] @ c), 6)
            op = t.get("orig_path")
            oi = pos.get(op) if op else None
            row[n + "_orig"] = (round(float(V[oi] @ c), 6)
                                if oi is not None and okf[oi] else "")
        rows.append(row)

    cols = (["analysis", "enroll_speaker", "condition", "test_speaker", "label",
             "test_sec", "phrase", "sec_delta", "neutral_sec", "clip_id"]
            + [c for n in have for c in (n, n + "_orig")])
    out = DATA / "scores.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    print(f"\n[written] {out}  ({len(rows)} rows x {len(have)} encoders)")
    n_orig = sum(1 for r in rows if r.get(have[0] + "_orig") != "")
    print(f"[preprocessing arm] {n_orig} rows have an un-denoised twin score")
    print(f"[guard] {_free_gb():.1f} GB free at exit")


if __name__ == "__main__":
    main()
