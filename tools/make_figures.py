"""Static versions of the live graphs, for readers without JavaScript and for GitHub. Reads assets/data/lab.json.

    python tools/make_figures.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "assets/data/lab.json").read_text(encoding="utf-8"))
F1, SIZES = LAB["race"]["f1"], LAB["race"]["sizes"]
NAME = {"words": "Counting words", "map": "Map of meaning", "bert": "BERT"}
STYLE = {"words": ("#8a7d7a", "s", "--"), "map": ("#2a78d6", "o", "-"), "bert": ("#8d1216", "D", "-")}
INKS = ["#2a78d6", "#b3262b", "#2f7d6d", "#c26a12", "#7a5aa6", "#4d6b1f", "#b0468c", "#5b6b7a", "#0f8fa8", "#a07a00"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8a7d7a",
                     "axes.titlelocation": "left", "axes.titleweight": "bold", "figure.dpi": 150, "savefig.facecolor": "white"})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / f"{name}.png", metadata={"Software": None})
    plt.close(fig)


def race(which, name):
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.9), sharey=True)
    for a, lang, title in zip(ax, ("es", "en"), ("Spanish (Peru)", "English (Waterloo)")):
        for m in which:
            c, mark, dash = STYLE[m]
            a.plot(SIZES, [100 * v for v in F1[m][lang][lang]], color=c, marker=mark, ls=dash, lw=2.4, label=NAME[m])
        a.set(xscale="log", title=title, xlabel="Comments to learn from")
        a.set_xticks(SIZES, [f"{n:,}" for n in SIZES]); a.minorticks_off(); a.grid(axis="y", color="#ece4e1")
    ax[0].set_ylabel("Macro F1 (%)")
    if len(which) > 1:
        ax[1].legend(frameon=False, loc="lower right")
    save(fig, name)


def cross():
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.7))
    for a, m in zip(ax, NAME):
        v = np.array([[F1[m][i][j][-1] for j in ("es", "en")] for i in ("es", "en")]) * 100
        a.imshow(v, cmap="Blues", vmin=30, vmax=100)
        for i in range(2):
            for j in range(2):
                a.text(j, i, f"{v[i, j]:.1f}%", ha="center", va="center", weight="bold", size=14, color="white" if v[i, j] > 72 else "#211a1a")
        a.set(title=NAME[m], xlabel="Tested in"); a.set_xticks([0, 1], ["Spanish", "English"]); a.set_yticks([0, 1], ["Spanish", "English"])
        a.spines[:].set_visible(False); a.tick_params(length=0)
    ax[0].set_ylabel("Learned in")
    save(fig, "5-cross")


def survey():
    S = LAB["survey"]
    fig, ax = plt.subplots(figsize=(8, 3.9))
    for k, (t, c, h, label) in enumerate((("es", "#8d1216", "", "Learned from Peru, in Spanish"), ("en", "#2a78d6", "//", "Learned from Waterloo, in English"))):
        for i, m in enumerate(NAME):
            v = 100 * S["f1"][m][t]
            ax.barh(i + (k - .5) * .38, v, .34, color=c, hatch=h, edgecolor="white", label=label if not i else None)
            ax.text(v + 1, i + (k - .5) * .38, f"{v:.1f}%", va="center", size=10)
    ax.axvline(50, color="#211a1a", ls="--", lw=1)
    ax.set_yticks(range(3), NAME.values()); ax.invert_yaxis(); ax.set(xlim=(0, 100), xlabel=f"Macro F1 on {S['n']} answers of the Regina survey (%)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.45, 1.2), ncol=2)
    save(fig, "6-survey")


def topics():
    T = LAB["topics"]
    V, xy = T["views"]["10"], np.array(T["xy"])
    lab = np.array(V["label"])
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    ax.scatter(*xy[lab < 0].T, s=4, color="#c9bfbb", linewidths=0)
    for i, t in enumerate(V["topics"]):
        p = xy[lab == i]
        ax.scatter(*p.T, s=7, color=INKS[i % len(INKS)], linewidths=0)
        if len(p):
            ax.text(*np.median(p, 0), t["name"], ha="center", va="center", size=8.5, weight="bold", bbox=dict(boxstyle="round,pad=.25", fc="white", ec=INKS[i % len(INKS)], alpha=.92))
    ax.invert_yaxis(); ax.axis("off")
    save(fig, "7-topics")


def quality():
    Q = T = LAB["topics"]["quality"]
    fig, ax = plt.subplots(1, 4, figsize=(11, 3.3))
    for a, (k, title) in zip(ax, (("coherence", "Coherence"), ("diversity", "Diversity"), ("match", "Match with people"), ("stable", "Stability"))):
        for m, c, mark, label in (("lda", "#8a7d7a", "s", "LDA"), ("bertopic", "#8d1216", "D", "BERTopic")):
            a.plot([q["k"] for q in Q], [q[m][k] for q in Q], color=c, marker=mark, lw=2.2, ls="--" if m == "lda" else "-", label=label)
        a.set(title=title, xlabel="Topics", ylim=(0, 1)); a.set_xticks([q["k"] for q in T]); a.grid(axis="y", color="#ece4e1")
    ax[0].legend(frameon=False)
    save(fig, "7-quality")


if __name__ == "__main__":
    race(["words"], "2-words"); race(["words", "map"], "3-map"); race(list(NAME), "4-race")
    cross(); survey(); topics(); quality()
