"""Figures for the paper, drawn only from the CSV files in results/."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ORDER = ["Raw", "Raw+PCA", "Z", "Z+PCA"]
COLOUR = {"Raw": "#2a78d6", "Raw+PCA": "#eb6834", "Z": "#1baf7a", "Z+PCA": "#eda100"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e0"

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9.5, "axes.titlelocation": "left",
    "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
})


def silhouette_by_k(res, out):
    curves = pd.read_csv(res / "k_curves.csv")
    fig, ax = plt.subplots(figsize=(4.6, 2.8))
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    for name in ORDER:
        c = curves[curves["recipe"] == name]
        ax.plot(c["k"], c["silhouette"], color=COLOUR[name], linewidth=1.6, marker="o", markersize=4, label=name,
                linestyle=(0, (2, 1.5)) if name == "Raw+PCA" else "-")
    ax.axvline(7, color=MUTED, linewidth=0.8, linestyle=":")
    ax.text(7.1, ax.get_ylim()[1] * 0.97, "7 varieties", color=MUTED, fontsize=8, va="top")
    ax.set_xlabel("Number of clusters k")
    ax.set_ylabel("Silhouette (fit part)")
    ax.set_xticks(range(2, 13))
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.17), handlelength=1.4, columnspacing=1.0, fontsize=8)
    fig.savefig(out / "fig1_silhouette_by_k.png")
    plt.close(fig)


def scores_panel(res, out):
    s = pd.read_csv(res / "scores.csv")
    s = s[s["k_source"] == "k=7"].set_index("recipe").loc[ORDER]
    nulls = pd.read_csv(res / "null_silhouette.csv").set_index("recipe").loc[ORDER]
    y = list(range(len(ORDER)))[::-1]
    colours = [COLOUR[n] for n in ORDER]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.2), sharey=True)
    panels = [("Silhouette, own space", "silhouette_own"), ("Silhouette, common space", "silhouette_common"),
              ("ARI against hidden varieties", "ari")]
    for ax, (title, col) in zip(axes, panels):
        ax.barh(y, s[col], color=colours, height=0.55)
        ax.set_title(title)
        ax.set_xlim(0, 1 if col == "ari" else 0.75)
        ax.grid(axis="x", color=GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        for yi, value in zip(y, s[col]):
            end = s.loc[ORDER[y.index(yi)], "ari_high"] if col == "ari" else value
            ax.text(end + 0.015, yi, f"{value:.2f}", va="center", fontsize=8, color=INK)
    axes[0].set_yticks(y, ORDER)
    axes[0].scatter(nulls["silhouette_shuffled"], y, marker="D", s=26, color=INK, zorder=3, label="Shuffled data")
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=8, handletextpad=0.2)
    low, high = s["ari"] - s["ari_low"], s["ari_high"] - s["ari"]
    axes[2].errorbar(s["ari"], y, xerr=[low, high], fmt="none", ecolor=INK, elinewidth=1, capsize=2)
    fig.tight_layout()
    fig.savefig(out / "fig2_scores_at_k7.png")
    plt.close(fig)


def stability_panel(res, out):
    t = pd.read_csv(res / "stability.csv")
    y = list(range(len(ORDER)))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 2.0), sharey=True, sharex=True)
    for ax, (check, title) in zip(axes, [("restarts", "30 single-start runs"), ("bootstrap", "30 bootstrap refits")]):
        rows = t[t["check"] == check].set_index("recipe").loc[ORDER]
        for yi, name in zip(y, ORDER):
            ax.plot([rows.loc[name, "min_ari"], rows.loc[name, "mean_ari"]], [yi, yi], color=COLOUR[name], linewidth=1.6)
            ax.scatter(rows.loc[name, "mean_ari"], yi, color=COLOUR[name], s=36, zorder=3)
            ax.text(rows.loc[name, "mean_ari"] + 0.02, yi, f"{rows.loc[name, 'mean_ari']:.2f}", va="center", fontsize=8, color=INK)
        ax.set_title(title)
        ax.grid(axis="x", color=GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Pairwise ARI (line: worst pair, dot: mean)")
    axes[0].set_yticks(y, ORDER)
    axes[0].set_xlim(0, 1.08)
    fig.tight_layout()
    fig.savefig(out / "fig3_stability.png")
    plt.close(fig)


def make_all(results_dir):
    res = Path(results_dir)
    out = res / "figures"
    out.mkdir(parents=True, exist_ok=True)
    silhouette_by_k(res, out)
    scores_panel(res, out)
    stability_panel(res, out)
    return out


if __name__ == "__main__":
    make_all(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "results")
