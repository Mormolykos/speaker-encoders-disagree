"""
I09 as a NULL-VARIATION CONTROL — run across EVERY encoder.

Panos, 2026-08-28: I09 is an OpenAI TTS voice, not a human. His
prediction follows immediately - a synthetic voice has no larynx, no fatigue,
no session state, so it should show ZERO drift across languages where a human
shows real drift.

If it holds, I09 is not a contaminant to discard. It is a control no
published speaker-robustness study has, because nobody records a synthetic
voice through the same pipeline, same script and same conditions as their
humans:

  I09 across languages  = the INSTRUMENT's noise floor
  Pan       across languages  = noise floor + real human variation
  the gap                     = the physiological component

Retrospective support already in the project record (2026-08-13, two enrollment
sets): humans 0.62-0.85 same-identity, I09 0.996.

File selection happens ONCE, before any model loads, so every encoder scores
exactly the same audio. Reads only; writes nothing but a printed table.
"""
import random
from pathlib import Path

import numpy as np

A1 = Path(r"<CORPUS>\Dataset A1")
A2 = Path(r"<CORPUS>\Dataset A2")

# the nine languages Pan and I09 share
SHARED = ["French", "German", "Japanese", "Mandarin", "Norwegian",
          "Portuguese", "Russian", "Spanish", "Swedish"]
MIN_BYTES = 48000 * 4 * 1.2
PER_LANG = 10


def main():
    import encoders as E

    who = {
        "Pan (HUMAN)":     lambda l: A1 / f"Male/Pan/{l}/Neutral",
        "I09 (TTS)": lambda l: A2 / f"Female/I09/{l}/Neutral",
    }

    random.seed(20260828)
    picks = {}
    for name, fn in who.items():
        picks[name] = {}
        for l in SHARED:
            d = fn(l)
            if not d.exists():
                continue
            files = [f for f in sorted(d.glob("*.wav")) if f.stat().st_size > MIN_BYTES]
            random.shuffle(files)
            if files:
                picks[name][l] = files[:PER_LANG]
        tot = sum(len(v) for v in picks[name].values())
        print(f"[files] {name:18s} {len(picks[name])} languages, {tot} clips", flush=True)

    results = {}
    for enc_name in E.ALL:
        try:
            enc = E.build(enc_name)
        except Exception as ex:
            print(f"[skip] {enc_name}: {type(ex).__name__}: {ex}", flush=True)
            continue
        per = {}
        for who_name, langs in picks.items():
            per[who_name] = {}
            for l, files in langs.items():
                v, _ = enc.embed_many(files)
                if len(v):
                    per[who_name][l] = v
        summary = {}
        for who_name, langs in per.items():
            if len(langs) < 2:
                continue
            within, across = [], []
            names = sorted(langs)
            for i, a in enumerate(names):
                A_ = langs[a]
                if len(A_) > 1:
                    M = A_ @ A_.T
                    iu = np.triu_indices(len(A_), k=1)
                    within += M[iu].tolist()
                for b in names[i + 1:]:
                    across += (A_ @ langs[b].T).ravel().tolist()
            summary[who_name] = (float(np.mean(within)), float(np.mean(across)))
        results[enc_name] = summary
        print(f"[done] {enc_name}", flush=True)

    print("\n" + "=" * 96)
    print("NULL-VARIATION CONTROL — cross-language drift, human vs synthetic, every encoder")
    print("A synthetic voice has no larynx. Its drift IS the instrument's noise floor.")
    print("=" * 96)
    hdr = (f"{'encoder':16s} {'hum within':>11s} {'hum across':>11s} {'H drop':>8s}"
           f" {'TTS within':>11s} {'TTS across':>11s} {'T drop':>8s} {'physio':>8s}")
    print(hdr)
    print("-" * len(hdr))
    for enc_name, s in results.items():
        if "Pan (HUMAN)" not in s or "I09 (TTS)" not in s:
            print(f"{enc_name:16s} incomplete")
            continue
        hw, hx = s["Pan (HUMAN)"]
        sw, sx = s["I09 (TTS)"]
        hd, sd_ = hw - hx, sw - sx
        print(f"{enc_name:16s} {hw:11.4f} {hx:11.4f} {hd:8.4f}"
              f" {sw:11.4f} {sx:11.4f} {sd_:8.4f} {hd - sd_:8.4f}")

    print("\n'physio' = human drop minus synthetic drop: the part of apparent identity")
    print("drift caused by a body rather than by the encoder. Near zero or negative")
    print("means the encoder is reacting to language and content, not to the speaker.")
    print("\nCAVEAT: n=10 clips per language, short clips, one human. This bounds what")
    print("the instrument can claim; it is not a published effect size.")


if __name__ == "__main__":
    main()
