"""
STAGE 1 - build the frozen trial list. Metadata only. No model, no GPU.

Runs BEFORE any encoder loads and its output is frozen. Five encoders x six
conditions x eight speakers is a large surface on which to find a flattering
comparison after the fact; fixing trials first removes that freedom.

REVISION 2 (2026-08-28). Revision 1 was audited before it was ever scored and
six flaws were found. They are fixed here and named so they are not
reintroduced:

  F1 FATAL - impostors were drawn from the target condition where a speaker had
     it and from NEUTRAL where they did not, so the impostor pool's composition
     CHANGED PER CONDITION. Cross-condition EER differences would then partly
     measure impostor composition. Now: impostors are SAME-CONDITION ONLY, and
     any speaker lacking that condition is excluded and REPORTED.
  F2 - analysis B had no impostors at all, so it could not yield an EER. Now it
     has phrase-matched impostors: a different speaker saying the SAME phrase in
     the SAME condition. The parallel script makes this possible and it is a
     tighter content control than the whisper literature uses.
  F3 - analysis A scored clip->centroid and analysis B scored clip->clip. Two
     different quantities presented side by side; this is the same mistake made
     earlier in the identity measurement. Now BOTH score clip -> the speaker's
     held-out NEUTRAL enrollment centroid. A and B differ only in how test
     clips are SELECTED, never in what is computed.
  F4 - I09 was in the impostor pool. It is an OpenAI TTS voice, not a
     human (confirmed by the owner 2026-08-28). A synthetic voice in a human
     trial list measures the wrong thing. Excluded here; it has its own
     null-variation control experiment.
  F5 - the preprocessing arm and the Greek arm were declared and never built.
     Both are implemented below.
  F6 - a fixed 80-clip requirement SILENTLY DROPPED Irini, the only A2 speaker
     with all six conditions, and dropped I03 and I04. Now the enrollment
     size adapts per speaker and every exclusion is written to the report.

THE CONFOUND THIS EXISTS TO KILL
--------------------------------
Measured here: neutral averages 1.4-1.9 s, shouting 2.5-3.6 s, and for the SAME
PHRASE shouting runs +0.85 s longer. Published ERes2NetV2 numbers on Vox1-O are
0.61% EER at full duration, 0.98% at 3 s, 1.48% at 2 s - EER more than DOUBLES
across the range our contrast straddles. Uncontrolled we would measure "short
clips embed badly" and report it as "neutral differs from shouting".

DECLARED TRADE-OFF: neutral's median is ~1.14 s and the band is 1.8-3.2 s, so
analysis A samples neutral's upper tail - atypically long neutral clips - while
shouting's median sits inside the band. Duration matching removes one bias by
introducing a representativeness one. Analysis B is the complement: content held
exactly constant, duration recorded as a covariate rather than removed. Neither
alone is sufficient; that is why both are pre-registered.
"""
import argparse, json, random, struct
from collections import defaultdict
from pathlib import Path

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")
ORIG_ROOT = Path(r"<CORPUS_ORIGINAL>")   # preprocessing A/B arm
# NOTE the trailing separator. Path(r"D:") is DRIVE-RELATIVE in pathlib, not
# the root of D:, so relative_to() fails silently and the preprocessing arm
# comes out empty. Verified: filenames match 1359/1359 across the two copies.
PROC_ROOT = Path("D:/")                     # what everything else uses

TARGETS = {
    "Chrisa":  A1 / "Female/Chrisa/English",
    "Elena":   A1 / "Female/Elena/English",
    "Gianna":  A1 / "Female/Gianna/English",
    "Giouli":  A1 / "Female/Giouli/English",
    "Synovia": A1 / "Female/Synovia/English",
    "Fotis":   A1 / "Male/Fotis/English",
    "Pan":     A1 / "Male/Pan/English",
    "Irini":   A2 / "Female/Irini/English",
}
# neutral-only speakers are fully usable as impostors. I09 is EXCLUDED:
# it is an OpenAI TTS voice, not a human (F4).
IMPOSTOR_EXTRA = {
    "I01": A2 / "Female/I01/English",
    "I03":  A2 / "Female/I03/English",
    "I04":    A2 / "Female/I04/English",
    "I05":     A2 / "Female/I05/English",
    "I06":  A2 / "Female/I06/English",
    "I07":    A2 / "Female/I07/English",
    "I08":  A2 / "Female/I08/English",
    "I02": A2 / "Female/I02/Spanish",
}
CONDITIONS = ["Angry", "Happy", "Scared", "Shouting", "Whisper"]
NEUTRAL = "Neutral"
GREEK = {"Giouli": A1 / "Female/Giouli/Greek", "Pan": A1 / "Male/Pan/Greek"}

# Fixed impostor population (F1b). Only speakers holding EVERY condition, so
# the impostor set is identical in every cell and cross-condition EER compares
# like with like. These are exactly the targets.
IMPOSTOR_SET = list(TARGETS)


def wav_seconds(p: Path):
    try:
        with open(p, "rb") as f:
            head = f.read(44)
        if len(head) < 44 or head[:4] != b"RIFF":
            return None
        br = struct.unpack("<I", head[28:32])[0]
        return (p.stat().st_size - 44) / br if br else None
    except OSError:
        return None


def phrase_id(p: Path):
    return p.stem.split("_", 1)[0] if "_" in p.stem else p.stem


def scan(cell: Path):
    if not cell.exists():
        return []
    out = []
    for p in sorted(cell.glob("*.wav")):
        d = wav_seconds(p)
        if d:
            out.append({"path": str(p), "sec": round(d, 3), "phrase": phrase_id(p)})
    return out


def original_twin(path_str: str):
    """Same clip on the un-denoised drive, or None. Never writes there."""
    p = Path(path_str)
    try:
        rel = p.relative_to(PROC_ROOT / "datasets")
    except ValueError:
        return None
    twin = ORIG_ROOT / rel
    return str(twin) if twin.exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", type=float, nargs=2, default=[1.8, 3.2])
    ap.add_argument("--per-cell", type=int, default=40)
    ap.add_argument("--enroll", type=int, default=40)
    ap.add_argument("--min-enroll", type=int, default=20,
                    help="F6: adapt rather than silently drop a speaker")
    ap.add_argument("--min-test", type=int, default=15)
    ap.add_argument("--impostors-per-speaker", type=int, default=8)
    ap.add_argument("--seed", type=int, default=20260828)
    args = ap.parse_args()
    random.seed(args.seed)
    lo, hi = args.band
    here = Path(__file__).parent
    everyone = {**TARGETS, **IMPOSTOR_EXTRA}
    excl = []          # every exclusion, reported not hidden

    # ---------------- inventory ----------------
    print("scanning (header reads only)...", flush=True)
    inv, inband = {}, {}
    for spk, base in everyone.items():
        for cond in [NEUTRAL] + CONDITIONS:
            clips = scan(base / cond)
            if clips:
                inv[(spk, cond)] = clips
                inband[(spk, cond)] = [c for c in clips if lo <= c["sec"] <= hi]
        print(f"  {spk}", flush=True)
    for spk, base in GREEK.items():
        for cond in [NEUTRAL] + CONDITIONS:
            clips = scan(base / cond)
            if clips:
                inv[(spk + "@el", cond)] = clips
                inband[(spk + "@el", cond)] = [c for c in clips if lo <= c["sec"] <= hi]

    # ---------------- enrollment, adaptive (F6) ----------------
    enroll, heldout = {}, {}
    for spk in everyone:
        pool = list(inband.get((spk, NEUTRAL), []))
        random.shuffle(pool)
        n_enr = min(args.enroll, max(args.min_enroll, len(pool) - args.min_test))
        if len(pool) < args.min_enroll + args.min_test:
            excl.append((spk, NEUTRAL, "enrollment",
                         f"only {len(pool)} in-band neutral clips; need "
                         f"{args.min_enroll}+{args.min_test}"))
            continue
        enroll[spk] = pool[:n_enr]
        heldout[spk] = pool[n_enr:n_enr + args.per_cell]
    for spk in GREEK:
        pool = list(inband.get((spk + "@el", NEUTRAL), []))
        random.shuffle(pool)
        if len(pool) >= args.min_enroll + args.min_test:
            enroll[spk + "@el"] = pool[:args.enroll]
            heldout[spk + "@el"] = pool[args.enroll:args.enroll + args.per_cell]

    enrolled_paths = {s: {c["path"] for c in v} for s, v in enroll.items()}

    def free(spk, cond):
        """In-band clips for a cell, never anything used for enrollment."""
        return [c for c in inband.get((spk, cond), [])
                if c["path"] not in enrolled_paths.get(spk, set())]

    # ---------------- ANALYSIS A: duration-matched ----------------
    trials = []

    def add(a, enroll_spk, cond, test_spk, label, clip, **extra):
        t = {"analysis": a, "enroll_speaker": enroll_spk, "condition": cond,
             "test_speaker": test_spk, "label": label,
             "clip_id": clip["path"], "test_sec": clip["sec"],
             "phrase": clip["phrase"]}
        t["orig_path"] = original_twin(clip["path"])
        t.update(extra)
        trials.append(t)

    for spk in TARGETS:
        if spk not in enroll:
            continue
        for cond in ["NeutralHeldout"] + CONDITIONS:
            test = heldout[spk] if cond == "NeutralHeldout" else free(spk, cond)
            if len(test) < args.min_test:
                excl.append((spk, cond, "analysisA_genuine",
                             f"{len(test)} in-band clips < min-test {args.min_test}"))
                continue
            test = random.sample(test, min(args.per_cell, len(test)))
            for c in test:
                add("A", spk, cond, spk, "genuine", c)

            # F1 + F1b: impostors from the SAME condition only, drawn from a
            # FIXED speaker set. F1 alone left a residual confound: the
            # neutral-only speakers can only appear in the neutral cell, so the
            # impostor POPULATION still changed per condition (7 speakers for
            # Angry, 15 for Neutral). Cross-condition EER would then compare
            # different impostor populations. The impostor pool is therefore
            # the other TARGETS, who all have every condition - identical
            # composition in every cell.
            ocond = NEUTRAL if cond == "NeutralHeldout" else cond
            for other in IMPOSTOR_SET:
                if other == spk:
                    continue
                pool = free(other, ocond)
                if len(pool) < args.impostors_per_speaker:
                    excl.append((other, ocond, f"analysisA_impostor_for_{spk}",
                                 f"{len(pool)} in-band clips; same-condition only, "
                                 f"no substitution"))
                    continue
                for c in random.sample(pool, args.impostors_per_speaker):
                    add("A", spk, cond, other, "impostor", c)

            # The neutral-only speakers are not discarded - they widen the
            # impostor pool for the NEUTRAL cell only, reported separately as
            # an EXTENDED arm and never pooled into the cross-condition
            # comparison.
            if cond == "NeutralHeldout":
                for other in IMPOSTOR_EXTRA:
                    pool = free(other, NEUTRAL)
                    if len(pool) < args.impostors_per_speaker:
                        continue
                    for c in random.sample(pool, args.impostors_per_speaker):
                        add("A_ext", spk, cond, other, "impostor", c)

    # ---------------- ANALYSIS B: phrase-matched ----------------
    # Same computation as A (clip -> enrollment centroid, F3). Only the
    # SELECTION differs: content is held exactly constant and the duration
    # difference is recorded as a covariate instead of being removed.
    for spk in TARGETS:
        if spk not in enroll:
            continue
        neu = {c["phrase"]: c for c in inv.get((spk, NEUTRAL), [])}
        for cond in CONDITIONS:
            cc = {c["phrase"]: c for c in inv.get((spk, cond), [])}
            shared = sorted(set(neu) & set(cc))
            if len(shared) < args.min_test:
                excl.append((spk, cond, "analysisB", f"only {len(shared)} shared phrases"))
                continue
            picked = random.sample(shared, min(args.per_cell, len(shared)))
            for ph in picked:
                add("B", spk, cond, spk, "genuine", cc[ph],
                    sec_delta=round(cc[ph]["sec"] - neu[ph]["sec"], 3),
                    neutral_sec=neu[ph]["sec"])
                # F2: phrase-matched impostors - a DIFFERENT speaker, SAME
                # phrase, SAME condition. Content identical on both sides.
                others = [o for o in everyone if o != spk and (o, cond) in inv]
                random.shuffle(others)
                for other in others[:3]:
                    om = {c["phrase"]: c for c in inv[(other, cond)]}
                    if ph in om and om[ph]["path"] not in enrolled_paths.get(other, set()):
                        add("B", spk, cond, other, "impostor", om[ph],
                            sec_delta=round(om[ph]["sec"] - neu[ph]["sec"], 3),
                            neutral_sec=neu[ph]["sec"])

    # ---------------- ANALYSIS G: Greek secondary ----------------
    # Labelled separately and NEVER pooled into the main estimate. Only two
    # speakers have Greek, so it cannot carry a multi-speaker claim.
    for spk in GREEK:
        key = spk + "@el"
        if key not in enroll:
            continue
        for cond in ["NeutralHeldout"] + CONDITIONS:
            test = heldout[key] if cond == "NeutralHeldout" else free(key, cond)
            if len(test) < args.min_test:
                excl.append((key, cond, "analysisG", f"{len(test)} in-band clips"))
                continue
            for c in random.sample(test, min(args.per_cell, len(test))):
                add("G", key, cond, key, "genuine", c)
            other = "Pan@el" if spk == "Giouli" else "Giouli@el"
            pool = free(other, NEUTRAL if cond == "NeutralHeldout" else cond)
            for c in random.sample(pool, min(args.per_cell, len(pool))):
                add("G", key, cond, other, "impostor", c)
            # cross-language impostor: the SAME person in English. If an encoder
            # scores this as an impostor, it is tracking language, not identity.
            eng = free(spk, NEUTRAL if cond == "NeutralHeldout" else cond)
            for c in random.sample(eng, min(args.per_cell, len(eng))):
                add("G", key, cond, spk, "same_speaker_other_language", c)

    # ---------------- write ----------------
    out = here / "trials.jsonl"
    with open(out, "w", encoding="utf-8") as fh:
        for t in trials:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(here / "enrollment.json", "w", encoding="utf-8") as fh:
        json.dump({k: [c["path"] for c in v] for k, v in enroll.items()}, fh, indent=1)

    # ---------------- report ----------------
    L = ["# Trial manifest — FROZEN", "",
         f"Seed `{args.seed}` · band **{lo}–{hi} s** · enrollment adaptive "
         f"(target {args.enroll}, floor {args.min_enroll}) · "
         f"{args.impostors_per_speaker} impostor clips per impostor speaker.", "",
         "Built before any encoder was loaded. Every encoder scores exactly these trials.",
         "", "## Enrollment (neutral only, held out from all testing)", "",
         "| speaker | enrolled | held-out neutral |", "|---|---:|---:|"]
    for s in sorted(enroll):
        L.append(f"| {s} | {len(enroll[s])} | {len(heldout.get(s, []))} |")

    counts = defaultdict(lambda: defaultdict(int))
    for t in trials:
        counts[(t["analysis"], t["condition"])][t["label"]] += 1
    L += ["", "## Trial counts", "",
          "| analysis | condition | genuine | impostor | other |", "|---|---|---:|---:|---:|"]
    for (a, c), d in sorted(counts.items()):
        other = sum(v for k, v in d.items() if k not in ("genuine", "impostor"))
        L.append(f"| {a} | {c} | {d['genuine']} | {d['impostor']} | {other or ''} |")

    dl = defaultdict(list)
    for t in trials:
        if t["analysis"] == "B" and t["label"] == "genuine":
            dl[t["condition"]].append(t["sec_delta"])
    if dl:
        L += ["", "## Duration covariate (analysis B, same phrase)", "",
              "| condition | pairs | mean Δ vs neutral (s) |", "|---|---:|---:|"]
        for c, v in sorted(dl.items()):
            L.append(f"| {c} | {len(v)} | {sum(v)/len(v):+.2f} |")

    twins = sum(1 for t in trials if t.get("orig_path"))
    L += ["", "## Preprocessing arm", "",
          f"{twins} of {len(trials)} trials have an un-denoised twin on "
          f"`{ORIG_ROOT}`. Those are scored a second time to test whether "
          "spectral denoising changes the identity measurement — the whisper "
          "literature reports that noise affects whispered speech more than "
          "modal speech, so this cannot be assumed neutral."]

    L += ["", "## EXCLUSIONS — reported, never substituted", ""]
    if excl:
        L += ["| speaker | condition | stage | reason |", "|---|---|---|---|"]
        for s, c, st, r in sorted(excl):
            L.append(f"| {s} | {c} | {st} | {r} |")
    else:
        L.append("None.")

    (here / "trials_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"\n[written] {out}  ({len(trials)} trials)")
    print(f"[written] trials_summary.md  ({len(excl)} exclusions recorded)")


if __name__ == "__main__":
    main()
