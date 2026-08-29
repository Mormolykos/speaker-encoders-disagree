"""
Figures for Experiment A. Reads scores.csv only; recomputes nothing that
analyze_trials.py already established, and invents nothing.

Four figures:
  fig1_eer_by_condition   the headline: EER x condition x encoder, A and B
  fig2_mechanism          WHY campplus fails - genuine vs impostor densities
  fig3_per_speaker        per-speaker EER under shouting, no speaker averaged away
  fig4_denoise            H4: denoised vs original, same trials
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
# RELEASE LAYOUT: score tables live in data/, code in code/. Data is read from
# there; anything a script writes still lands beside the script. Falls back to
# the flat layout of the original working folder.
DATA = HERE.parent / "data" if (HERE.parent / "data").is_dir() else HERE
FIG = HERE / "figures"
ENC = ["ecapa", "campplus", "redimnet_b2", "redimnet_b6", "redimnet_b6_lm"]
CONDS = ["NeutralHeldout", "Happy", "Angry", "Scared", "Whisper", "Shouting"]
NICE = {"NeutralHeldout": "Neutral\n(held out)", "Happy": "Happy", "Angry": "Angry",
        "Scared": "Scared", "Whisper": "Whisper", "Shouting": "Shouting"}
COL = {"ecapa": "#8c8c8c", "campplus": "#d1495b", "redimnet_b2": "#a4c2a5",
       "redimnet_b6": "#2e6f95", "redimnet_b6_lm": "#61a5c2"}


def eer(gen, imp):
    gen, imp = np.asarray(gen, float), np.asarray(imp, float)
    if gen.size == 0 or imp.size == 0:
        return np.nan
    th = np.unique(np.concatenate([gen, imp]))
    frr = (gen[None, :] < th[:, None]).mean(axis=1)
    far = (imp[None, :] >= th[:, None]).mean(axis=1)
    i = np.argmin(np.abs(frr - far))
    return float((frr[i] + far[i]) / 2)


def load():
    return list(csv.DictReader(open(DATA / "scores.csv", encoding="utf-8")))


def sub(rows, **kw):
    return [r for r in rows
            if all(r.get(k) == v for k, v in kw.items())]


def scores(rows, col, label):
    return [float(r[col]) for r in rows if r["label"] == label and r.get(col, "") != ""]


def fig1(rows):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    for ax, analysis, title in zip(axes, ("A", "B"),
                                   ("Analysis A — duration-matched (primary)",
                                    "Analysis B — phrase-matched")):
        rs = sub(rows, analysis=analysis)
        conds = [c for c in CONDS if sub(rs, condition=c)]
        x = np.arange(len(conds))
        w = 0.16
        for i, e in enumerate(ENC):
            vals = [eer(scores(sub(rs, condition=c), e, "genuine"),
                        scores(sub(rs, condition=c), e, "impostor")) for c in conds]
            ax.bar(x + (i - 2) * w, vals, w, label=e, color=COL[e],
                   edgecolor="white", linewidth=0.6)
        ax.set_xticks(x)
        ax.set_xticklabels([NICE[c] for c in conds], fontsize=9)
        ax.set_title(title, fontsize=11)
        ax.grid(axis="y", alpha=0.25, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("EER  (lower is better)")
    axes[0].legend(frameon=False, fontsize=9, ncol=2)
    fig.suptitle("Speaker-encoder error rate under expressive phonation\n"
                 "identical frozen trials for every encoder", fontsize=12.5, y=1.04)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_eer_by_condition.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def fig2(rows):
    """Why campplus fails: its IMPOSTOR scores are too high."""
    rs = sub(rows, analysis="A", condition="Shouting")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True, sharey=True)
    for ax, e in zip(axes, ("campplus", "redimnet_b6")):
        g = scores(rs, e, "genuine")
        m = scores(rs, e, "impostor")
        bins = np.linspace(-0.2, 1.0, 46)
        ax.hist(m, bins=bins, alpha=0.75, label="impostor", color="#d1495b", density=True)
        ax.hist(g, bins=bins, alpha=0.75, label="genuine", color="#2e6f95", density=True)
        ax.set_title(f"{e}   EER {eer(g, m):.3f}", fontsize=11)
        ax.set_xlabel("cosine to neutral enrollment centroid")
        ax.grid(axis="y", alpha=0.25, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("density")
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle("Why CAMPPlus fails under shouting: the impostors score too high\n"
                 "genuine scores are comparable; the separation is not",
                 fontsize=12.5, y=1.06)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_mechanism.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def fig3(rows):
    """Per speaker, shouting. Protocol section 13: nobody gets averaged away."""
    rs = sub(rows, analysis="A", condition="Shouting")
    spks = sorted({r["enroll_speaker"] for r in rs})
    M = np.full((len(spks), len(ENC)), np.nan)
    for i, s in enumerate(spks):
        for j, e in enumerate(ENC):
            r2 = sub(rs, enroll_speaker=s)
            M[i, j] = eer(scores(r2, e, "genuine"), scores(r2, e, "impostor"))
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    im = ax.imshow(M, cmap="RdYlGn_r", vmin=0, vmax=max(0.35, np.nanmax(M)), aspect="auto")
    ax.set_xticks(range(len(ENC)))
    ax.set_xticklabels(ENC, rotation=25, ha="right", fontsize=9)
    ax.set_yticks(range(len(spks)))
    ax.set_yticklabels(spks, fontsize=9)
    for i in range(len(spks)):
        for j in range(len(ENC)):
            if M[i, j] == M[i, j]:
                ax.text(j, i, f"{M[i,j]:.2f}", ha="center", va="center", fontsize=8.5,
                        color="black")
    ax.set_title("Per-speaker EER under shouting\nno speaker averaged away", fontsize=12)
    fig.colorbar(im, ax=ax, label="EER", fraction=0.04)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_per_speaker.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def fig4(rows):
    """H4: does spectral denoising change the measurement?"""
    rs = sub(rows, analysis="A")
    conds = [c for c in CONDS if sub(rs, condition=c)]
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    x = np.arange(len(conds)); w = 0.16
    for i, e in enumerate(ENC):
        d = []
        for c in conds:
            r2 = [r for r in sub(rs, condition=c) if r.get(e + "_orig", "") != ""]
            if len(r2) < 40:
                d.append(np.nan); continue
            a = eer(scores(r2, e, "genuine"), scores(r2, e, "impostor"))
            b = eer(scores(r2, e + "_orig", "genuine"), scores(r2, e + "_orig", "impostor"))
            d.append(b - a)
        ax.bar(x + (i - 2) * w, d, w, label=e, color=COL[e], edgecolor="white", linewidth=0.6)
    ax.axhline(0, color="#333", linewidth=0.9)
    ax.set_xticks(x); ax.set_xticklabels([NICE[c] for c in conds], fontsize=9)
    ax.set_ylabel("EER(original) − EER(denoised)")
    ax.set_title("H4 — spectral denoising barely moves the measurement\n"
                 "whisper is among the least affected, contrary to the prior concern",
                 fontsize=12)
    ax.legend(frameon=False, fontsize=9, ncol=3)
    ax.grid(axis="y", alpha=0.25, linewidth=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_denoise.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    rows = load()
    print(f"[in] {len(rows)} rows")
    for f in (fig1, fig2, fig3, fig4):
        f(rows)
        print(f"[fig] {f.__name__}")
    print(f"[written] {FIG}")
