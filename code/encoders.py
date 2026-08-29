"""
One interface over every speaker encoder in the benchmark.

Each encoder receives IDENTICAL audio - the same file, loaded the same way,
resampled to 16 kHz mono by the same code path. The only per-encoder freedom is
whatever that encoder's own published recipe requires. Nothing gets a
favourable subset.

All current candidates happen to take a raw 16 kHz waveform and return a
192-dim embedding, which removes a whole class of preprocessing confound:

  ecapa          speechbrain/spkrec-ecapa-voxceleb   ~20 M   Apache-2.0
                 The INCUMBENT under audit. Not the expected winner.
  campplus       inside Chatterbox s3gen.pt          6.85 M  MIT
                 MANDATORY: this is the encoder Chatterbox itself uses, so it
                 is the only one whose verdict transfers to the TTS result.
  redimnet_b2    torch.hub IDRnD/ReDimNet b2 ptn     5.07 M  MIT
  redimnet_b6    torch.hub IDRnD/ReDimNet b6 ptn    15.02 M  MIT
  redimnet_b6_lm torch.hub IDRnD/ReDimNet b6 ft_lm  15.02 M  MIT
                 Large-margin finetuned. ReDimNet2 reports 0.287% EER on
                 Vox1-O; the whisper paper uses ReDimNet-B2 as its baseline.

Embeddings are L2-normalised on the way out. Cosine is then a dot product -
but cosine is SUPPORTING evidence only. The primary comparison is EER and
d-prime, because cosine scales are not comparable between encoders.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import numpy as np
try:  # RELEASE: the audio and model libraries are needed only to EXTRACT
    # embeddings. The analyses import this module for its registry alone.
    import soundfile as sf

    import torchaudio
    if not hasattr(torchaudio, "list_audio_backends"):
        torchaudio.list_audio_backends = lambda: ["soundfile"]  # type: ignore

    import torch
except ModuleNotFoundError:  # metadata-only import, e.g. from integrity_pass.py
    sf = torch = torchaudio = None  # type: ignore

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
SR = 16000

REGISTRY: dict[str, dict] = {
    "ecapa":          {"params_m": 20.8, "license": "Apache-2.0", "dim": 192,
                       "source": "speechbrain/spkrec-ecapa-voxceleb"},
    "campplus":       {"params_m": 6.85, "license": "MIT", "dim": 192,
                       "source": "chatterbox s3gen.pt speaker_encoder"},
    "redimnet_b2":    {"params_m": 5.07, "license": "MIT", "dim": 192,
                       "source": "torch.hub IDRnD/ReDimNet b2/ptn/vox2"},
    "redimnet_b6":    {"params_m": 15.02, "license": "MIT", "dim": 192,
                       "source": "torch.hub IDRnD/ReDimNet b6/ptn/vox2"},
    "redimnet_b6_lm": {"params_m": 15.02, "license": "MIT", "dim": 192,
                       "source": "torch.hub IDRnD/ReDimNet b6/ft_lm/vox2"},
    # Added 2026-08-28 after the owner pressed, correctly, on using the
    # strongest available weights rather than the strongest in the first repo
    # found. A benchmark that omits the current best invites exactly one
    # reviewer question.
    "redimnet2_b6": {"params_m": 12.39, "license": "MIT", "dim": 192,
                     "source": "torch.hub PalabraAI/redimnet2 b6/lm/vox2 "
                               "(0.29% EER Vox1-O, arXiv 2603.11841)"},
    # Different TRAINING CORPUS, not merely more parameters: VoxBlink2 is 110k
    # speakers against VoxCeleb2's 6k. Tests whether training data, rather than
    # architecture, drives robustness to phonation.
    "redimnet_M_vb2": {"params_m": 4.81, "license": "MIT", "dim": 192,
                       "source": "torch.hub IDRnD/ReDimNet M/ft_mix/vb2+vox2+cnc"},
    # --- corpus-vs-size control, added 2026-08-28 -----------------------------
    # A single VoxBlink2 model differs from the VoxCeleb2 models in corpus AND
    # architecture AND size, so one point cannot separate them. Four VoxBlink2
    # models against seven VoxCeleb2 models turns a point into a pattern, and
    # S_vb2 (3.15 M) against b3_vox2 (3.23 M) is near size-matched, which
    # removes size as an explanation for that pair at least.
    "redimnet_M_vb2_ptn": {"params_m": 4.81, "license": "MIT", "dim": 192,
                           "source": "torch.hub IDRnD/ReDimNet M/ptn/vb2"},
    "redimnet_S_vb2": {"params_m": 3.15, "license": "MIT", "dim": 192,
                       "source": "torch.hub IDRnD/ReDimNet S/ft_mix/vb2+vox2+cnc"},
    "redimnet_S_vb2_ptn": {"params_m": 3.15, "license": "MIT", "dim": 192,
                           "source": "torch.hub IDRnD/ReDimNet S/ptn/vb2"},
    "redimnet_b3": {"params_m": 3.23, "license": "MIT", "dim": 192,
                    "source": "torch.hub IDRnD/ReDimNet b3/ft_lm/vox2 "
                              "(size-matched control for S_vb2)"},
    "redimnet_b5": {"params_m": 7.66, "license": "MIT", "dim": 192,
                    "source": "torch.hub IDRnD/ReDimNet b5/ft_lm/vox2"},
    # --- fine-tuning test, added 2026-08-28 ----------------------------------
    # The "fine-tuning costs expressive robustness" signal rested on two
    # VoxBlink2 pairs, one established and one suggestive. Too thin to state.
    # These add pretrain-only twins for three VoxCeleb2 architectures, giving
    # five ptn-vs-finetuned pairs across BOTH corpora. If the direction reverses
    # for VoxCeleb2 the signal is corpus-specific, and saying so is the finding.
    "redimnet_b3_ptn": {"params_m": 3.23, "license": "MIT", "dim": 192,
                        "source": "torch.hub IDRnD/ReDimNet b3/ptn/vox2"},
    "redimnet_b5_ptn": {"params_m": 7.66, "license": "MIT", "dim": 192,
                        "source": "torch.hub IDRnD/ReDimNet b5/ptn/vox2"},
}

# Which corpus each ReDimNet checkpoint was trained on. The paper's second
# finding rests on this split, so it is declared here rather than inferred
# from a model name at analysis time.
TRAINING_CORPUS = {
    "ecapa": "VoxCeleb2", "campplus": "unknown (ships in Chatterbox)",
    "redimnet_b2": "VoxCeleb2", "redimnet_b3": "VoxCeleb2",
    "redimnet_b5": "VoxCeleb2", "redimnet_b6": "VoxCeleb2",
    "redimnet_b3_ptn": "VoxCeleb2", "redimnet_b5_ptn": "VoxCeleb2",
    "redimnet_b6_lm": "VoxCeleb2", "redimnet2_b6": "VoxCeleb2",
    "redimnet_M_vb2": "VoxBlink2+", "redimnet_M_vb2_ptn": "VoxBlink2",
    "redimnet_S_vb2": "VoxBlink2+", "redimnet_S_vb2_ptn": "VoxBlink2",
}


def load_wav16(path: str | Path) -> torch.Tensor:
    """Identical for every encoder. soundfile, mono, 16 kHz, shape [1, T]."""
    wav, sr = sf.read(str(path), dtype="float32", always_2d=False)
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    t = torch.from_numpy(wav).float().unsqueeze(0)
    return torchaudio.functional.resample(t, sr, SR) if sr != SR else t


def _l2(x: np.ndarray) -> np.ndarray:
    return x / (np.linalg.norm(x) + 1e-12)


class Encoder:
    def __init__(self, name: str, fn: Callable[[torch.Tensor], torch.Tensor], device: str):
        self.name, self._fn, self.device = name, fn, device
        self.meta = REGISTRY[name]

    def embed(self, path: str | Path) -> np.ndarray | None:
        wav = load_wav16(path)
        if wav.shape[-1] < SR * 0.4:          # under 0.4 s: refuse, do not guess
            return None
        with torch.no_grad():
            e = self._fn(wav.to(self.device))
        return _l2(e.squeeze().float().cpu().numpy())

    def embed_many(self, paths, progress_every=0):
        out, kept = [], []
        for i, p in enumerate(paths, 1):
            e = self.embed(p)
            if e is not None:
                out.append(e); kept.append(str(p))
            if progress_every and i % progress_every == 0:
                print(f"    {self.name}: {i}/{len(paths)}", flush=True)
        return (np.asarray(out) if out else np.zeros((0, self.meta["dim"]))), kept


def build(name: str, device: str | None = None) -> Encoder:
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")

    if name == "ecapa":
        from speechbrain.inference import SpeakerRecognition
        m = SpeakerRecognition.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb",
            savedir=str(HERE / "pretrained_spkrec"),
            run_opts={"device": device})
        return Encoder(name, lambda w: m.encode_batch(w), device)

    if name == "campplus":
        # Chatterbox ships CAMPPlus inside s3gen.pt under speaker_encoder.*
        import glob
        from chatterbox.models.s3gen.xvector import CAMPPlus
        ckpt = glob.glob(str(Path.home() / ".cache/huggingface/hub"
                             / "models--ResembleAI--chatterbox/snapshots/*/s3gen.pt"))[0]
        sd = torch.load(ckpt, map_location="cpu", weights_only=True)
        sub = {k[len("speaker_encoder."):]: v for k, v in sd.items()
               if k.startswith("speaker_encoder.")}
        m = CAMPPlus()
        missing, unexpected = m.load_state_dict(sub, strict=False)
        if missing:
            raise RuntimeError(f"campplus: {len(missing)} missing keys, refusing to guess")
        m.to(device).eval()
        return Encoder(name, lambda w: m.inference(w), device)

    if name == "redimnet2_b6":
        # separate repo, lowercase entry point, train_type is 'lm' not 'ft_lm'
        m = torch.hub.load("PalabraAI/redimnet2", "redimnet2", model_name="b6",
                           train_type="lm", dataset="vox2", trust_repo=True)
        m.to(device).eval()
        return Encoder(name, lambda w: m(w), device)

    if name.startswith("redimnet"):
        cfg = {"redimnet_b2": ("b2", "ptn", "vox2"),
               "redimnet_b3": ("b3", "ft_lm", "vox2"),
               "redimnet_b5": ("b5", "ft_lm", "vox2"),
               "redimnet_b3_ptn": ("b3", "ptn", "vox2"),
               "redimnet_b5_ptn": ("b5", "ptn", "vox2"),
               "redimnet_b6": ("b6", "ptn", "vox2"),
               "redimnet_b6_lm": ("b6", "ft_lm", "vox2"),
               "redimnet_M_vb2": ("M", "ft_mix", "vb2+vox2+cnc"),
               "redimnet_M_vb2_ptn": ("M", "ptn", "vb2"),
               "redimnet_S_vb2": ("S", "ft_mix", "vb2+vox2+cnc"),
               "redimnet_S_vb2_ptn": ("S", "ptn", "vb2")}[name]
        m = torch.hub.load("IDRnD/ReDimNet", "ReDimNet", model_name=cfg[0],
                           train_type=cfg[1], dataset=cfg[2], trust_repo=True)
        m.to(device).eval()
        return Encoder(name, lambda w: m(w), device)

    raise ValueError(f"unknown encoder {name!r}; known: {sorted(REGISTRY)}")


ALL = [
    # incumbent, and the one Chatterbox conditions on
    "ecapa", "campplus",
    # VoxCeleb2-trained (~6k speakers)
    "redimnet_b2", "redimnet_b3", "redimnet_b5", "redimnet_b6",
    "redimnet_b6_lm", "redimnet2_b6",
    "redimnet_b3_ptn", "redimnet_b5_ptn",
    # VoxBlink2-trained (~110k speakers)
    "redimnet_M_vb2", "redimnet_M_vb2_ptn", "redimnet_S_vb2", "redimnet_S_vb2_ptn",
]


if __name__ == "__main__":
    import sys
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"device={dev}\n")
    probe = torch.randn(1, SR * 3)
    for n in (sys.argv[1:] or ALL):
        try:
            e = build(n, dev)
            with torch.no_grad():
                v = e._fn(probe.to(dev))
            v = v.squeeze()
            print(f"OK   {n:16s} dim={tuple(v.shape)}  "
                  f"{e.meta['params_m']:5.2f} M  {e.meta['license']:10s} {e.meta['source']}")
        except Exception as ex:
            print(f"FAIL {n:16s} {type(ex).__name__}: {ex}")
