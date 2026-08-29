"""Integrity audit. Verifies claims about the pipeline against the actual files.

Not an experiment: adds no data, changes nothing, runs no model. It checks the
things an audit must not take on trust.
"""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
sys.path.insert(0, str(HERE))

trials = [json.loads(l) for l in (DATA / "trials.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
enroll = json.loads((DATA / "enrollment.json").read_text(encoding="utf-8"))
scores = list(csv.DictReader(open(DATA / "scores.csv", encoding="utf-8")))

print("=" * 78)
print("1. ENROLLMENT LEAKAGE — is any test clip also an enrollment clip?")
enrolled = {p for v in enroll.values() for p in v}
leaked = [t for t in trials if t["clip_id"] in enrolled]
print(f"   enrollment clips: {len(enrolled)}   trials: {len(trials)}")
print(f"   LEAKED: {len(leaked)}   {'PASS' if not leaked else 'FAIL'}")

print("\n2. PER-SPEAKER LEAKAGE — enrollment of speaker S used as S's own test?")
bad = [t for t in trials if t["clip_id"] in set(enroll.get(t["test_speaker"], []))]
print(f"   {len(bad)}   {'PASS' if not bad else 'FAIL'}")

print("\n3. GENUINE/IMPOSTOR LABELS — does label match speaker identity?")
mis = [t for t in trials
       if (t["label"] == "genuine") != (t["enroll_speaker"] == t["test_speaker"])
       and t["label"] in ("genuine", "impostor")]
print(f"   mislabelled: {len(mis)}   {'PASS' if not mis else 'FAIL'}")

print("\n4. IMPOSTOR POPULATION — identical speaker set in every condition? (analysis A)")
pools = defaultdict(set)
for t in trials:
    if t["analysis"] == "A" and t["label"] == "impostor":
        pools[t["condition"]].add(t["test_speaker"])
sets = list(pools.values())
same = all(s == sets[0] for s in sets) if sets else False
for c, s in sorted(pools.items()):
    print(f"   {c:16s} {len(s)} speakers: {','.join(sorted(s))}")
print(f"   IDENTICAL ACROSS CONDITIONS: {same}   {'PASS' if same else 'FAIL'}")

print("\n5. TRIAL BALANCE — genuine/impostor counts per condition (analysis A)")
cnt = Counter((t["condition"], t["label"]) for t in trials if t["analysis"] == "A")
for c in sorted(pools):
    print(f"   {c:16s} genuine {cnt[(c,'genuine')]:4d}  impostor {cnt[(c,'impostor')]:4d}"
          f"  ratio {cnt[(c,'impostor')]/max(cnt[(c,'genuine')],1):.2f}")

print("\n6. SCORE COMPLETENESS — missing scores per encoder (analysis A)")
import encoders as E
encs = [e for e in E.ALL if e in scores[0]]
a_rows = [r for r in scores if r["analysis"] == "A"]
for e in encs:
    miss = sum(1 for r in a_rows if r.get(e, "") == "")
    print(f"   {e:22s} missing {miss:4d} / {len(a_rows)}")
print("   (identical counts => no encoder scored a different subset)")

print("\n7. SPEAKER DEPENDENCE — how many enroll speakers does each impostor serve?")
serve = defaultdict(set)
for t in trials:
    if t["analysis"] == "A" and t["label"] == "impostor":
        serve[t["test_speaker"]].add(t["enroll_speaker"])
for s, v in sorted(serve.items()):
    print(f"   {s:10s} appears under {len(v)} enroll speakers")
print("   CONSEQUENCE: impostor clips are reused across enroll speakers, so")
print("   resampling ENROLL speakers does not fully decorrelate impostor trials.")

print("\n8. MULTIPLE COMPARISONS — how many 95% intervals were computed?")
n = 13 + 6 + 5 + 11 + 14  # vs-leader, matched, finetune, campplus, marginals
print(f"   approximately {n} intervals at alpha=0.05, NO correction applied")
print(f"   expected false positives under the null: ~{n*0.05:.1f}")

print("\n9. DURATION BAND — are analysis-A test clips actually inside 1.8-3.2 s?")
outside = [t for t in trials if t["analysis"] == "A" and not (1.8 <= t["test_sec"] <= 3.2)]
print(f"   outside band: {len(outside)} / {sum(1 for t in trials if t['analysis']=='A')}"
      f"   {'PASS' if not outside else 'FAIL'}")

print("\n10. DURATION BY LABEL — do genuine and impostor differ in length?")
import statistics
for c in sorted(pools):
    g = [t["test_sec"] for t in trials if t["analysis"]=="A" and t["condition"]==c and t["label"]=="genuine"]
    i = [t["test_sec"] for t in trials if t["analysis"]=="A" and t["condition"]==c and t["label"]=="impostor"]
    if g and i:
        print(f"   {c:16s} genuine {statistics.median(g):.2f}s  impostor {statistics.median(i):.2f}s"
              f"  diff {statistics.median(g)-statistics.median(i):+.2f}s")
