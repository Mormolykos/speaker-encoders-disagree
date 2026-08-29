"""Build the public release tree from the private working folder.

WHY THIS SCRIPT IS IN THE REPOSITORY
------------------------------------
The measurements were made against a private, rights-cleared corpus that cannot
be released. What CAN be released is everything downstream of the audio: the
score tables, the trial manifest, the analysis code and the full decision
record. That is enough to recompute every statistic in the paper.

Getting from one to the other means removing things, and a reader is entitled to
know exactly what was removed rather than take "anonymised" on trust. So the
transform lives here, in the repository it produced, and it ends with a scan that
fails loudly if anything it was supposed to remove survived.

WHAT IS REMOVED, AND WHY
------------------------
1. **Every filesystem path.** Each corpus filename embeds the sentence that was
   spoken (`0702_I_saw_your_shadow_in_my_dreams.wav`). The 1,360-phrase script is
   a private asset; publishing 11,935 paths publishes the script. Paths are
   reduced to the four-digit phrase ID, which is what the analysis actually uses
   — it needs to know two clips carry the same sentence, not what the sentence
   is.

2. **The impostor pool's names.** Nine identities appear only as impostors. They
   are not named in the published paper, so naming them here would be new
   disclosure buying nothing. They become I01-I09.

WHAT IS NOT REMOVED, AND WHY NOT
--------------------------------
**The eight target speakers keep their given names.** They are already published:
the per-speaker table in the paper (DOI 10.5281/zenodo.22158030) lists them
against their error rates. Pseudonymising them here while the paper names them
would not protect anyone — it would only stop a reader lining this repository up
against the paper it documents. Given names only, no surnames, from the author's
own studio corpus recorded under signed contracts.

If that call is ever revised, it has to be revised in the paper first, and this
script is where the change goes.

Usage:  python prepare_release.py [--check-only]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from pathlib import Path

SRC = Path(r"C:\Users\User\Desktop\greek_tts")
DST = Path(__file__).parent

csv.field_size_limit(10_000_000)

# --------------------------------------------------------------------------
# Identities.
# --------------------------------------------------------------------------
# The eight speakers who produced all six phonation conditions. These are the
# rows of the per-speaker table in the published paper.
TARGETS = ["Chrisa", "Elena", "Fotis", "Gianna", "Giouli", "Irini", "Pan",
           "Synovia"]

# Neutral-only identities used solely to populate the impostor side. Never
# named in the paper, so never named here. `Isablela` is a synthetic voice and
# is flagged as such in data/README.md, because that fact carries scientific
# weight (it is the null control in retraction 3).
IMPOSTORS = ["Gabriela", "Isablela", "Jasmine", "Maria", "Nina", "Parastu",
             "Sofia", "Stelina", "ZPolyglot"]

PSEUDONYM = {name: f"I{i:02d}" for i, name in enumerate(sorted(IMPOSTORS), 1)}

# --------------------------------------------------------------------------
# Text redaction.
# --------------------------------------------------------------------------
# Order matters: the longest, most specific patterns run first, so a general
# rule cannot eat a fragment a specific rule was going to handle.
PATH_RULES: list[tuple[re.Pattern[str], str]] = [
    # A corpus filename carries the spoken sentence. Keep the phrase ID, drop
    # the words. This runs before the drive-prefix rules so it catches the
    # filename wherever it appears, quoted or not.
    (re.compile(r"\b(\d{4})_[^\\/\"'\s,\]]*?\.wav", re.IGNORECASE), r"\1.wav"),
    # Drive-rooted corpus locations. Matched without requiring a trailing
    # separator, because these appear both as full paths and as bare roots in
    # prose, and both single- and double-backslash forms occur (the latter
    # inside Python string literals). Longest alternative first so
    # `datasetsoriginal` is never eaten by the `datasets` rule.
    (re.compile(r"[A-Za-z]:(?:\\\\|\\|/)datasetsoriginal"),
     "<CORPUS_ORIGINAL>"),
    (re.compile(r"[A-Za-z]:(?:\\\\|\\|/)datasets"), "<CORPUS>"),
    # The denoised copy is named by its folder, sometimes with a drive in
    # front and sometimes on its own in prose.
    (re.compile(r"[A-Za-z]:(?:\\\\|\\|/)clean 2 after Spectral Denoise"),
     "<CORPUS_DENOISED>"),
    (re.compile(r"clean 2 after Spectral Denoise"), "<CORPUS_DENOISED>"),
    # The author's home directory: reveals a local account name and the
    # location of a credential file. Neither belongs in a public repository.
    (re.compile(r"[A-Za-z]:\\\\Users\\\\[^\\\"'\s]+\\\\"), r"<HOME>\\\\"),
    (re.compile(r"[A-Za-z]:\\Users\\[^\\\"'\s]+\\"), r"<HOME>\\"),
    (re.compile(r"[A-Za-z]:/Users/[^/\"'\s]+/"), "<HOME>/"),
]

NAME_RULES = [(re.compile(rf"\b{re.escape(n)}\b"), p)
              for n, p in sorted(PSEUDONYM.items(), key=lambda kv: -len(kv[0]))]


def redact(text: str) -> str:
    for pat, rep in PATH_RULES:
        text = pat.sub(rep, text)
    for pat, rep in NAME_RULES:
        text = pat.sub(rep, text)
    return text


def speaker(name: str) -> str:
    """Map one speaker label. Handles the `Name@el` language-subset suffix."""
    base, _, suffix = name.partition("@")
    mapped = PSEUDONYM.get(base, base)
    return f"{mapped}@{suffix}" if suffix else mapped


PHRASE = re.compile(r"(\d{4})")


def phrase_id(path: str) -> str:
    """The four-digit script index a corpus filename starts with."""
    m = PHRASE.search(Path(path).name)
    return m.group(1) if m else ""


def clip_id(path: str) -> str:
    """A stable opaque name for one recording: `Speaker/Language/Condition/NNNN`.

    This replaces the path column outright rather than simply deleting it,
    because several checks turn on *clip identity* and would silently weaken if
    the column just vanished. The enrollment-leakage audit asks whether any test
    clip is also an enrollment clip; that question needs a key, not a path.

    The corpus lays out as `...\\Dataset A1\\Female\\Chrisa\\English\\Neutral\\0702_<sentence>.wav`,
    so speaker, language and condition are the three parents of the file and the
    phrase is its four-digit script index. Keeping all four preserves the
    one-to-one mapping with the original paths — asserted below, not assumed —
    while the spoken sentence, the drive and the directory layout do not ship.
    """
    p = Path(path.replace("\\", "/"))
    parts = p.parts
    if len(parts) < 4:
        return phrase_id(path)
    spk, lang, cond = parts[-4], parts[-3], parts[-2]
    return f"{speaker(spk)}/{lang}/{cond}/{phrase_id(path)}"


# --------------------------------------------------------------------------
# File manifests. Explicit, so the release cannot silently grow.
# --------------------------------------------------------------------------
CODE_TABLE = [  # runs against data/ in this repository, no audio required
    "integrity_pass.py", "analyze_final.py", "analyze_trials.py",
    "analyze_d.py", "dcore.py", "tiebreak_check.py",
    "audit_integrity.py", "make_figures.py",
    # Imported by the analyses above for their declared constants, so they have
    # to sit beside them. `encoders.py` holds the panel registry — parameter
    # counts, licences and TRAINING_CORPUS — which the paper's corpus split is
    # read from rather than inferred from model names at analysis time.
    # `build_enroll_d.py` holds Experiment D's frozen design constants.
    "encoders.py", "build_enroll_d.py",
]
CODE_AUDIO = [  # documents method; needs the corpus, so it cannot be re-run here
    "build_trials.py", "score_trials.py",
    # `control_d.py` re-scores every arm from the embedding cache rather than
    # reading the score table, so it belongs here despite being an analysis.
    # The cache is not released: an embedding is derived biometric data and
    # supports re-identification, which a score does not.
    "control_d.py",
    "score_d.py", "validate_d.py", "measure_identity.py", "analyze_effort.py",
    "analyze_phonation.py", "check_null_control.py", "check_zpolyglot.py",
    "atlas.py", "run_atlas.py", "analyze_atlas.py", "gate_f0.py",
    "gate_real.py", "tremor.py", "fear_vs_anger.py",
    "attack_b.py", "attack_b2.py", "attack_b3.py", "attack_b4.py",
    "attack_b5.py",
]
DOCS = [
    "DECISIONS.md",
    "PROTOCOL_A.md", "PROTOCOL_B.md", "PROTOCOL_C.md", "PROTOCOL_D.md",
    "RESULTS_A.md", "RESULTS_FINAL.md", "RESULTS_D.md", "trials_summary.md",
    "AUDIT.md", "INTEGRITY_PASS.md", "INTEGRITY_RUN.md", "TIEBREAK.md",
    "VOX1_VERIFICATION.md",
    "ATTACK_B.md", "ATTACK_B2.md", "ATTACK_B3.md", "ATTACK_B4.md",
    "ATTACK_B5.md", "ATTACK_B_VERDICT.md", "ATLAS_RESULTS.md",
    "GATE_F0.md", "GATE_REAL.md", "FEAR_VS_ANGER.md", "TTS_GAP.md",
    "VALIDATION_D.md", "ENROLL_D.md", "CONTROL_D.md",
    "RESET.md",
]
FIGURES = ["fig1_eer_by_condition.png", "fig2_mechanism.png",
           "fig3_per_speaker.png", "fig4_denoise.png"]

# `test_path` is not dropped but REPLACED, in place, by `clip_id`. `orig_path`
# points at the same recording in the un-denoised copy of the corpus, which the
# paired `*_orig` score columns already represent, so it carries no information
# the release loses.
PATH_TO_ID = "test_path"
DROP_COLUMNS = {"orig_path", "path"}

# Guards against the redaction quietly destroying clip identity: if two distinct
# recordings collapsed onto one id, the leakage audit would stop being able to
# see a leak. Populated during conversion and checked at the end.
_seen: dict[str, str] = {}
_collisions: list[tuple[str, str, str]] = []


def to_clip_id(path: str) -> str:
    cid = clip_id(path)
    prior = _seen.setdefault(cid, path)
    if prior != path:
        _collisions.append((cid, prior, path))
    return cid


# --------------------------------------------------------------------------
# Layout fix-up.
# --------------------------------------------------------------------------
# In the working folder every script sat beside its data. A repository wants
# code/ and data/ apart, so each script gets a DATA anchor and its reads and
# writes of the shipped tables are pointed at it. The guard means an unpacked
# copy that keeps the flat layout still works.
DATA_FILES = {"scores.csv", "scores_d.csv", "trials.jsonl", "trials_d.jsonl",
              "enrollment.json", "enroll_d.json", "null_band_d.json"}

ANCHOR = 'HERE = Path(__file__).parent'
ANCHOR_NEW = ANCHOR + """
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE"""

DATA_REF = re.compile(r"\bHERE\s*/\s*\"(" +
                      "|".join(re.escape(f) for f in sorted(DATA_FILES)) +
                      r")\"")


# The path column became `clip_id`, so the code that reads it follows. This is
# a rename, not a change of logic: every check that turned on path identity now
# turns on clip identity, which the collision assertion proves is the same
# partition of the recordings.
PATH_FIELD = re.compile(r"(?<=[\"'])test_path(?=[\"'])")

# `encoders.py` imports soundfile, torch and torchaudio to LOAD models and read
# audio. The analyses import it only for the registry constants — parameter
# counts and TRAINING_CORPUS — and making someone install torch to recompute a
# table from a CSV would be a pointless barrier. The guard makes the metadata
# importable on its own; anything that actually reads audio or builds an
# embedding still fails loudly, because the names are then None.
TORCH_IMPORT = """import soundfile as sf

import torchaudio
if not hasattr(torchaudio, "list_audio_backends"):
    torchaudio.list_audio_backends = lambda: ["soundfile"]  # type: ignore

import torch"""
TORCH_GUARDED = """try:  # RELEASE: the audio and model libraries are needed only to EXTRACT
    # embeddings. The analyses import this module for its registry alone.
    import soundfile as sf

    import torchaudio
    if not hasattr(torchaudio, "list_audio_backends"):
        torchaudio.list_audio_backends = lambda: ["soundfile"]  # type: ignore

    import torch
except ModuleNotFoundError:  # metadata-only import, e.g. from integrity_pass.py
    sf = torch = torchaudio = None  # type: ignore"""


# Per-file fixes the split layout forces. Each one is ASSERTED to apply: if the
# source changes, the build fails loudly rather than shipping a script that
# still exits 0 while computing nothing.
#
# `tiebreak_check.py` took its encoder list by listing `emb_cache/*.npy`. That
# directory is not published, so in the release the list came back empty and the
# script produced a table of zeros — while exiting 0. It was caught by diffing
# its output against the committed result, not by its exit code. The registry is
# the right source anyway, and it is what `audit_integrity.py` already uses.
PATCHES: dict[str, list[tuple[str, str]]] = {
    "tiebreak_check.py": [(
        '    encs = sorted({c for c in rows[0]} & set(\n'
        '        p.stem for p in (HERE / "emb_cache").glob("*.npy")))',
        '    # RELEASE: the panel is read from the declared registry rather than\n'
        '    # from a listing of the embedding cache, which is not published.\n'
        '    # Same fourteen names, and it is how audit_integrity.py selects\n'
        '    # its score columns.\n'
        '    import encoders as _E\n'
        '    encs = sorted({c for c in rows[0]} & set(_E.ALL))',
    )],
}


def relocate(text: str) -> str:
    text = PATH_FIELD.sub("clip_id", text)
    text = text.replace(TORCH_IMPORT, TORCH_GUARDED, 1)
    if ANCHOR not in text:
        return text
    text = text.replace(ANCHOR, ANCHOR_NEW, 1)
    return DATA_REF.sub(r'DATA / "\1"', text)


def copy_text(src: Path, dst: Path, code: bool = False) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    text = redact(src.read_text(encoding="utf-8"))
    if code:
        text = relocate(text)
        for old, new in PATCHES.get(src.name, []):
            if old not in text:
                raise SystemExit(
                    f"FAILED: patch for {src.name} no longer applies. The "
                    f"source changed; re-derive the patch rather than dropping "
                    f"it, or the released script will run and compute nothing.")
            text = text.replace(old, new, 1)
    dst.write_text(text, encoding="utf-8", newline="\n")


def convert_csv(src: Path, dst: Path) -> None:
    """Drop path columns, map speaker labels, keep everything else verbatim."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        original = reader.fieldnames or []
        fields = [("clip_id" if c == PATH_TO_ID else c) for c in original
                  if c not in DROP_COLUMNS]
        with dst.open("w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            n = 0
            for row in reader:
                if PATH_TO_ID in row:
                    row["clip_id"] = to_clip_id(row.pop(PATH_TO_ID))
                for key in ("enroll_speaker", "test_speaker", "speaker"):
                    if key in row and row[key]:
                        row[key] = speaker(row[key])
                writer.writerow({k: row.get(k, "") for k in fields})
                n += 1
    print(f"   {dst.name}: {n:,} rows, dropped "
          f"{sorted(DROP_COLUMNS & set(original))}, "
          f"{PATH_TO_ID} -> clip_id")


def convert_jsonl(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with src.open(encoding="utf-8") as fh, \
            dst.open("w", encoding="utf-8", newline="\n") as out:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get(PATH_TO_ID):
                if "phrase" not in rec:
                    rec["phrase"] = phrase_id(rec[PATH_TO_ID])
                rec[PATH_TO_ID] = to_clip_id(rec[PATH_TO_ID])
                rec["clip_id"] = rec.pop(PATH_TO_ID)
            for key in list(rec):
                if key in DROP_COLUMNS:
                    del rec[key]
            for key in ("enroll_speaker", "test_speaker", "speaker"):
                if key in rec and rec[key]:
                    rec[key] = speaker(rec[key])
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    print(f"   {dst.name}: {n:,} records")


def convert_manifest(src: Path, dst: Path) -> None:
    """Turn an enrollment manifest of paths into one of clip ids.

    Which clips were enrolled is part of the design and has to stay checkable —
    the leakage audit joins this against the trial list — but what those clips
    say does not.
    """
    dst.parent.mkdir(parents=True, exist_ok=True)

    def walk(node):
        if isinstance(node, dict):
            return {speaker(k): walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        if isinstance(node, str):
            return to_clip_id(node) if node.lower().endswith(".wav") \
                else redact(node)
        return node

    data = walk(json.loads(src.read_text(encoding="utf-8")))
    dst.write_text(json.dumps(data, indent=1, ensure_ascii=False),
                   encoding="utf-8", newline="\n")
    print(f"   {dst.name}: {len(data)} keys")


# --------------------------------------------------------------------------
# The gate. If this fails, nothing ships.
# --------------------------------------------------------------------------
LEAKS: list[tuple[str, re.Pattern[str]]] = [
    ("impostor name", re.compile(r"\b(" + "|".join(IMPOSTORS) + r")\b")),
    ("corpus path", re.compile(r"[A-Za-z]:[\\/]{1,2}datasets", re.IGNORECASE)),
    ("denoised path", re.compile(r"clean 2 after Spectral Denoise")),
    ("home directory", re.compile(r"[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}\w")),
    ("sentence in a filename", re.compile(r"\d{4}_[A-Za-z][^\s\\/\"']*\.wav")),
    ("credential", re.compile(
        r"(gho_[A-Za-z0-9]{16}|pypi-[A-Za-z0-9]{16}|"
        r"Bearer\s+[A-Za-z0-9._-]{20})")),
]
SCAN_SUFFIXES = {".md", ".py", ".csv", ".json", ".jsonl", ".txt", ".cff",
                 ".yml", ".yaml"}


def scan() -> int:
    found = 0
    for path in sorted(DST.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        if ".git" in path.parts or path.name == "prepare_release.py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pat in LEAKS:
            m = pat.search(text)
            if m:
                line = text[:m.start()].count("\n") + 1
                rel = path.relative_to(DST)
                print(f"   LEAK  {rel}:{line}  {label}: {m.group(0)[:70]!r}")
                found += 1
    return found


def build() -> None:
    print("1. data")
    convert_csv(SRC / "scores.csv", DST / "data" / "scores.csv")
    convert_csv(SRC / "scores_d.csv", DST / "data" / "scores_d.csv")
    convert_jsonl(SRC / "trials.jsonl", DST / "data" / "trials.jsonl")
    convert_jsonl(SRC / "trials_d.jsonl", DST / "data" / "trials_d.jsonl")
    # Filenames are kept exactly as the code expects them, so the analyses run
    # against the release unmodified. The CONTENTS change: a list of paths
    # becomes a list of phrase IDs.
    convert_manifest(SRC / "enrollment.json", DST / "data" / "enrollment.json")
    convert_manifest(SRC / "enroll_d.json", DST / "data" / "enroll_d.json")
    copy_text(SRC / "null_band_d.json", DST / "data" / "null_band_d.json")
    print("   null_band_d.json")

    # Clip identity must survive the redaction intact. If two recordings
    # collapsed onto one id, the enrollment-leakage audit would lose the
    # ability to detect a leak, which is exactly the check nobody can redo
    # without the audio.
    if _collisions:
        for cid, a, b in _collisions[:5]:
            print(f"   COLLISION {cid}\n     {a}\n     {b}")
        raise SystemExit(f"\nFAILED: {len(_collisions)} clip-id collision(s). "
                         "The redaction is lossy and must not ship.")
    print(f"   clip ids: {len(_seen):,} distinct, 1:1 with the source paths")

    print("2. code")
    for name in CODE_TABLE:
        src = SRC / name
        if src.exists():
            copy_text(src, DST / "code" / name, code=True)
        else:
            print(f"   MISSING {name}")
    for name in CODE_AUDIO:
        src = SRC / name
        if src.exists():
            copy_text(src, DST / "code" / "extraction" / name, code=True)
        else:
            print(f"   MISSING {name}")
    print(f"   {len(CODE_TABLE)} table-only, {len(CODE_AUDIO)} audio-dependent")

    print("3. docs")
    missing = []
    for name in DOCS:
        src = SRC / name
        if src.exists():
            copy_text(src, DST / "docs" / name)
        else:
            missing.append(name)
    print(f"   {len(DOCS) - len(missing)} copied"
          + (f", MISSING {missing}" if missing else ""))

    print("4. paper and figures")
    (DST / "paper").mkdir(exist_ok=True)
    for name in ("Speaker_encoders_disagree.pdf",):
        if (SRC / name).exists():
            shutil.copy2(SRC / name, DST / "paper" / name)
            print(f"   {name}")
    if (SRC / "PAPER_DRAFT.md").exists():
        copy_text(SRC / "PAPER_DRAFT.md", DST / "paper" / "PAPER_DRAFT.md")
        print("   PAPER_DRAFT.md (markdown source of the PDF)")
    (DST / "figures").mkdir(exist_ok=True)
    for name in FIGURES:
        if (SRC / name).exists():
            shutil.copy2(SRC / name, DST / "figures" / name)
        elif (SRC / "figures" / name).exists():
            shutil.copy2(SRC / "figures" / name, DST / "figures" / name)
    print(f"   {len(list((DST / 'figures').glob('*.png')))} figures")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true",
                    help="run the leak scan against the existing tree")
    args = ap.parse_args()

    if not args.check_only:
        if not SRC.exists():
            raise SystemExit(f"source folder not found: {SRC}\n"
                             "This script rebuilds the release from the private "
                             "working folder and only runs on the author's "
                             "machine. Use --check-only to re-scan the tree.")
        build()

    print("5. leak scan")
    found = scan()
    if found:
        raise SystemExit(f"\nFAILED: {found} leak(s). Nothing should be "
                         f"committed until this is zero.")
    print("   clean — no corpus path, sentence text, impostor name or "
          "credential in the tree")


if __name__ == "__main__":
    sys.exit(main())
