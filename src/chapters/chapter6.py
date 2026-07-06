"""Chapitre 6 - Qualification vs course (avantage de la pole)."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from viz_config import ACCENT, FG, SEQ_CMAP, BG
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (results.csv), 1950-2024"

GRID_LABELS = ["1. Pole", "2. 2e/3e ligne (2-3)", "3. Top 10 (4-10)",
               "4. Milieu (11-20)", "5. Fond de grille (21+)"]
FINISH_LABELS = ["A. Victoire", "B. Podium (2-3)", "C. Points (4-10)",
                 "D. Hors points (11-20)", "E. Fond (21+/abandon)"]


def _grid_bucket(g):
    if g == 1:
        return GRID_LABELS[0]
    if g <= 3:
        return GRID_LABELS[1]
    if g <= 10:
        return GRID_LABELS[2]
    if g <= 20:
        return GRID_LABELS[3]
    return GRID_LABELS[4]


def _finish_bucket(p):
    if p == 1:
        return FINISH_LABELS[0]
    if p <= 3:
        return FINISH_LABELS[1]
    if p <= 10:
        return FINISH_LABELS[2]
    if p <= 20:
        return FINISH_LABELS[3]
    return FINISH_LABELS[4]


def _fig_conversion_heatmap(results):
    r = results[results["grid"] > 0].copy()
    r["gb"] = r["grid"].apply(_grid_bucket)
    r["fb"] = r["positionOrder"].apply(_finish_bucket)
    ct = pd.crosstab(r["gb"], r["fb"], normalize="index") * 100
    ct = ct.reindex(index=GRID_LABELS, columns=FINISH_LABELS)

    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    sns.heatmap(ct, cmap=SEQ_CMAP, annot=True, fmt=".0f", cbar_kws={"label": "% des courses (par ligne)"},
                linewidths=0.6, linecolor=BG, ax=ax, annot_kws={"fontsize": 10})
    ax.set_xlabel("Résultat final")
    ax.set_ylabel("Position sur la grille de départ")
    ax.set_xticklabels([l.split(". ")[1] for l in FINISH_LABELS], rotation=20, ha="right")
    ax.set_yticklabels([l.split(". ")[1] for l in GRID_LABELS], rotation=0)
    fig.tight_layout()
    return fig


def _fig_pole_win_rate_by_decade(results):
    r = results[results["grid"] > 0].copy()
    r["decade"] = (r["year"] // 10) * 10
    pole = r[r["grid"] == 1]
    rate = pole.groupby("decade").apply(lambda g: (g["positionOrder"] == 1).mean() * 100, include_groups=False)
    labels = [f"{d}s" for d in rate.index]

    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    colors = [ACCENT if d == rate.index.max() else "#3a4048" for d in rate.index]
    bars = ax.bar(labels, rate.values, color=colors, width=0.6)
    ax.set_ylim(0, rate.values.max() * 1.25)
    ax.set_ylabel("% de victoires depuis la pole")
    ax.grid(axis="x", visible=False)
    for b, v in zip(bars, rate.values):
        ax.annotate(f"{v:.0f}%", (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=10, color=FG)
    fig.tight_layout()
    return fig


RAIN_ORDER = ["P1", "P5", "P10", "P15", "P20+"]


def _rain_cat(g):
    if g in (1, 5, 10, 15):
        return f"P{g}"
    if g >= 20:
        return "P20+"
    return None


def _fig_raincloud(results):
    r = results[results["grid"] > 0].copy()
    r["cat"] = r["grid"].apply(_rain_cat)
    sub = r.dropna(subset=["cat"]).copy()
    sub["finish"] = sub["positionOrder"].clip(upper=26)

    colors = cm_colors = [plt.get_cmap(SEQ_CMAP)(i / (len(RAIN_ORDER) - 1)) for i in range(len(RAIN_ORDER))]
    palette = dict(zip(RAIN_ORDER, colors))

    fig, ax = plt.subplots(figsize=(9.4, 6))
    sns.violinplot(data=sub, x="finish", y="cat", order=RAIN_ORDER, hue="cat",
                   palette=palette, legend=False, orient="h", ax=ax, inner=None,
                   cut=0, linewidth=0, width=0.95, saturation=1, alpha=0.6)
    sns.boxplot(data=sub, x="finish", y="cat", order=RAIN_ORDER, ax=ax, orient="h",
                width=0.14, showfliers=False, boxprops=dict(facecolor=BG, edgecolor=FG, zorder=3),
                whiskerprops=dict(color=FG, zorder=3), medianprops=dict(color=ACCENT, linewidth=2.2, zorder=4),
                capprops=dict(color=FG, zorder=3))

    ax.set_xlim(0, 27)
    ax.set_xlabel("Position à l'arrivée (26 = abandon ou hors classement)")
    ax.set_ylabel("Position sur la grille de départ")
    fig.tight_layout()
    return fig


def render(data, results):
    html = chapter_open(
        6, "qualification",
        "Partir en pole donne 42% de chances de gagner ; partir au fond de la grille, quasiment 0%",
        "La grille de départ n'est pas une simple formalité : elle conditionne fortement l'issue de "
        "la course, et de plus en plus au fil du temps. Ce chapitre quantifie précisément cet "
        "avantage.",
    )

    fig1 = _fig_conversion_heatmap(results)
    save_mpl(fig1, "ch6_conversion_heatmap")
    plt.close(fig1)
    html += chart_static(
        "Une pole position se transforme en victoire ou podium plus d'une fois sur deux",
        "Probabilité du résultat final selon la position sur la grille de départ, en % par ligne "
        "(sur 100 courses parties en pole, 42 se terminent par une victoire ; au-delà de la 20e "
        "place, aucune ne s'est jamais transformée en victoire)",
        "assets/img/ch6_conversion_heatmap.png",
        SOURCE,
    )

    fig2 = _fig_pole_win_rate_by_decade(results)
    save_mpl(fig2, "ch6_pole_win_rate")
    plt.close(fig2)
    html += chart_static(
        "L'avantage de la pole position n'a cessé de croître depuis les années 1980",
        "Part des poles position transformées en victoire, par décennie",
        "assets/img/ch6_pole_win_rate.png",
        SOURCE,
    )

    fig3 = _fig_raincloud(results)
    save_mpl(fig3, "ch6_raincloud")
    plt.close(fig3)
    html += chart_static(
        "Même depuis la pole, aucune course n'est jamais totalement écrite d'avance",
        "Distribution complète des positions d'arrivée pour cinq positions de départ repères "
        "(silhouette = densité, boîte = médiane et quartiles)",
        "assets/img/ch6_raincloud.png",
        SOURCE,
        tag="Raincloud plot",
    )

    html += chapter_close()
    return html
