"""Chapitre 7 - Strategie en piste (arrets aux stands)."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import seaborn as sns

from viz_config import ACCENT, ACCENT_SOFT, FG, FG_DIM, GRID, BG, team_palette
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (pit_stops.csv), 2011-2024 (données non disponibles avant 2011)"
OUTLIER_THRESHOLD = 60  # secondes


def _prep(data):
    ps = data["pit_stops"].merge(data["races"][["raceId", "year"]], on="raceId")
    ps["sec"] = ps["milliseconds"] / 1000
    return ps


def _fig_median_by_year(ps):
    med = ps.groupby("year")["sec"].median()

    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    ax.plot(med.index, med.values, color=ACCENT_SOFT, linewidth=2.2, marker="o", markersize=5)
    ax.set_ylim(0, med.values.max() * 1.3)
    ax.set_ylabel("Durée médiane d'un arrêt (secondes)")
    ax.set_xticks(med.index)
    ax.set_xticklabels(med.index, rotation=0)
    fig.tight_layout()
    return fig


def _fig_violin_by_year(ps):
    clean = ps[ps["sec"] <= OUTLIER_THRESHOLD]

    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    sns.violinplot(data=clean, x="year", y="sec", ax=ax, color="#3a4048",
                    inner="quartile", linewidth=0.8, cut=0)
    ax.set_xlabel("")
    ax.set_ylabel("Durée de l'arrêt (secondes)")
    fig.tight_layout()
    return fig


def _fastest_crew_by_year(data, ps):
    clean = ps[ps["sec"] <= 35]
    res = data["results"][["raceId", "driverId", "constructorId"]]
    merged = clean.merge(res, on=["raceId", "driverId"])
    cons_names = data["constructors"].set_index("constructorId")["name"]
    merged["team"] = merged["constructorId"].map(cons_names)

    med = merged.groupby(["year", "team"])["sec"].median().reset_index()
    fastest = med.loc[med.groupby("year")["sec"].idxmin()].sort_values("year")
    return fastest


def _fig_fastest_crew(fastest):
    top_teams = fastest["team"].value_counts().index.tolist()
    color_map = team_palette(top_teams)

    fig, ax = plt.subplots(figsize=(11, 5.4))
    for _, row in fastest.iterrows():
        ax.scatter(row["year"], row["sec"], s=110, color=color_map[row["team"]], zorder=3,
                   edgecolor=BG, linewidth=1)

    ax.plot(fastest["year"], fastest["sec"], color=GRID, linewidth=1, zorder=1, linestyle=":")

    offsets = [22, -28, 40]
    for i, (_, row) in enumerate(fastest.iterrows()):
        ax.annotate(row["team"], (row["year"], row["sec"]), xytext=(0, offsets[i % 3]),
                    textcoords="offset points", ha="center", fontsize=7.8,
                    color=color_map[row["team"]], fontweight="bold")

    ax.set_ylabel("Durée médiane du meilleur stand de l'année (secondes)")
    ax.set_xticks(fastest["year"])
    ax.set_ylim(fastest["sec"].min() - 2.5, fastest["sec"].max() + 2.5)
    fig.tight_layout()
    return fig


def render(data):
    ps = _prep(data)
    n_total = len(ps)
    n_outliers = (ps["sec"] > OUTLIER_THRESHOLD).sum()

    html = chapter_open(
        7, "strategie",
        "Un arrêt aux stands dure environ 23 secondes, un chiffre étonnamment stable depuis 2011",
        "Les arrêts aux stands ne sont enregistrés dans ce jeu de données qu'à partir de 2011. Ce "
        "chapitre explore leur durée, leur variabilité, et la course à l'armement discrète que se "
        "livrent les écuries derrière ce chiffre stable.",
    )

    fig1 = _fig_median_by_year(ps)
    save_mpl(fig1, "ch7_median_by_year")
    plt.close(fig1)
    html += chart_static(
        "Pas de tendance nette : les arrêts standards oscillent entre 22 et 25 secondes",
        "Durée médiane d'un arrêt aux stands, par année (la médiane est préférée à la moyenne : "
        "quelques arrêts exceptionnels de plusieurs minutes fausseraient cette dernière)",
        "assets/img/ch7_median_by_year.png",
        SOURCE,
    )

    fig2 = _fig_violin_by_year(ps)
    save_mpl(fig2, "ch7_violin_by_year")
    plt.close(fig2)
    html += chart_static(
        "La dispersion des temps d'arrêt s'est resserrée : la routine s'est standardisée",
        f"Distribution des durées d'arrêt par année (arrêts de plus de {OUTLIER_THRESHOLD}s exclus, "
        f"soit {n_outliers} arrêts sur {n_total}, correspondant à des incidents ou pénalités)",
        "assets/img/ch7_violin_by_year.png",
        SOURCE,
    )

    fastest = _fastest_crew_by_year(data, ps)
    fig3 = _fig_fastest_crew(fastest)
    save_mpl(fig3, "ch7_fastest_crew")
    plt.close(fig3)
    html += chart_static(
        "Red Bull et Mercedes se disputent le titre officieux de l'écurie la plus rapide au stand",
        "Écurie ayant réalisé la médiane d'arrêts la plus rapide chaque saison "
        "(arrêts de plus de 35s exclus pour ne garder que les arrêts \"normaux\")",
        "assets/img/ch7_fastest_crew.png",
        SOURCE,
        tag="Scatter annoté",
    )

    html += chapter_close()
    return html
