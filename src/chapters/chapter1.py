"""Chapitre 1 - Naissance et croissance du championnat (1950-2024)."""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from scipy.interpolate import PchipInterpolator

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from viz_config import ACCENT, ACCENT_SOFT, FG_DIM, FG, QUALITATIVE
from blog_components import chart_static, chapter_open, chapter_close, stat_grid, save_mpl

SOURCE = "Ergast F1 dataset (races.csv, circuits.csv), 1950-2024"

CONTINENT = {
    "Austria": "Europe", "Azerbaijan": "Europe", "Belgium": "Europe", "France": "Europe",
    "Germany": "Europe", "Hungary": "Europe", "Italy": "Europe", "Monaco": "Europe",
    "Netherlands": "Europe", "Portugal": "Europe", "Russia": "Europe", "Spain": "Europe",
    "Sweden": "Europe", "Switzerland": "Europe", "Turkey": "Europe", "UK": "Europe",
    "Bahrain": "Asie/Moyen-Orient", "China": "Asie/Moyen-Orient", "India": "Asie/Moyen-Orient",
    "Japan": "Asie/Moyen-Orient", "Korea": "Asie/Moyen-Orient", "Malaysia": "Asie/Moyen-Orient",
    "Qatar": "Asie/Moyen-Orient", "Saudi Arabia": "Asie/Moyen-Orient", "Singapore": "Asie/Moyen-Orient",
    "UAE": "Asie/Moyen-Orient",
    "Argentina": "Amériques", "Brazil": "Amériques", "Canada": "Amériques", "Mexico": "Amériques",
    "USA": "Amériques", "United States": "Amériques",
    "Morocco": "Afrique", "South Africa": "Afrique",
    "Australia": "Océanie",
}
CONTINENT_ORDER = ["Europe", "Amériques", "Asie/Moyen-Orient", "Afrique", "Océanie"]


def _fig_races_per_year(races):
    by_year = races.groupby("year").size()

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    ax.fill_between(by_year.index, by_year.values, color=ACCENT, alpha=0.18, zorder=1)
    ax.plot(by_year.index, by_year.values, color=ACCENT_SOFT, linewidth=2.2, zorder=2)

    ax.set_ylim(0, by_year.values.max() * 1.15)
    ax.set_xlim(by_year.index.min(), by_year.index.max())
    ax.yaxis.set_major_locator(mticker.MultipleLocator(5))
    ax.set_ylabel("Nombre de Grands Prix")
    ax.set_xlabel("")

    # annotations directes plutot que legende
    ax.annotate("1950 : 7 courses\n(saison inaugurale)",
                xy=(1950, 7), xytext=(1953, 1.5),
                fontsize=9, color=FG_DIM,
                arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.8))
    ax.annotate("2020 : 17 courses\n(pandémie de Covid-19)",
                xy=(2020, 17), xytext=(1993, 22.5),
                fontsize=9, color=FG_DIM,
                arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.8))
    ax.annotate("2024 : 24 courses\n(record historique)",
                xy=(2024, 24), xytext=(1998, 27.5),
                fontsize=9, color=FG,
                arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.8))

    fig.tight_layout()
    return fig


def _fig_countries_per_decade(races, circuits):
    merged = races.merge(circuits[["circuitId", "country"]], on="circuitId")
    merged["decade"] = (merged["year"] // 10) * 10
    per_decade = merged.groupby("decade")["country"].nunique()
    labels = [f"{d}s" for d in per_decade.index]

    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    colors = [ACCENT if d == per_decade.index.max() else "#3a4048" for d in per_decade.index]
    bars = ax.bar(labels, per_decade.values, color=colors, width=0.62, zorder=2, edgecolor="none")
    ax.set_ylim(0, per_decade.values.max() * 1.2)
    ax.set_ylabel("Pays hotes distincts")
    ax.grid(axis="x", visible=False)

    for b, v in zip(bars, per_decade.values):
        ax.annotate(str(v), (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=10, color=FG)

    fig.tight_layout()
    return fig


def _fig_streamgraph(races, circuits):
    merged = races.merge(circuits[["circuitId", "country"]], on="circuitId")
    merged["continent"] = merged["country"].map(CONTINENT)
    merged["decade"] = (merged["year"] // 10) * 10

    counts = merged.groupby(["decade", "continent"]).size().unstack(fill_value=0)
    counts = counts.reindex(columns=CONTINENT_ORDER, fill_value=0)
    decades = counts.index.values.astype(float)

    # interpolation lissee (PCHIP: pas de depassement, garde des valeurs >= 0)
    x_fine = np.linspace(decades.min(), decades.max(), 300)
    smooth = {}
    for cat in CONTINENT_ORDER:
        interp = PchipInterpolator(decades, counts[cat].values)
        smooth[cat] = np.clip(interp(x_fine), 0, None)

    stack = np.array([smooth[c] for c in CONTINENT_ORDER])
    baseline = -stack.sum(axis=0) / 2

    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    colors = [ACCENT, QUALITATIVE[0], QUALITATIVE[1], QUALITATIVE[2], QUALITATIVE[7]]
    cum = baseline.copy()
    for cat, color in zip(CONTINENT_ORDER, colors):
        top = cum + smooth[cat]
        ax.fill_between(x_fine, cum, top, color=color, alpha=0.92, linewidth=0, label=cat)
        cum = top

    ax.set_xlim(decades.min(), decades.max())
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(False)
    ax.set_xticks(decades)
    ax.set_xticklabels([f"{int(d)}s" for d in decades])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=5, fontsize=8.8, frameon=False)

    fig.tight_layout()
    return fig


def render(data):
    races = data["races"]
    circuits = data["circuits"]

    total_seasons = races["year"].nunique()
    total_races = len(races)
    first_year, last_year = races["year"].min(), races["year"].max()

    html = chapter_open(
        1, "origines",
        "1950-2024 : la F1 est passée de 7 à 24 courses par an",
        "En 74 saisons, le championnat du monde de Formule 1 a changé d'échelle : plus de courses, "
        "plus de pays, plus de continents. Ce premier chapitre pose le décor de l'histoire que "
        "raconte ce blog.",
    )

    html += stat_grid([
        (f"{total_seasons}", "saisons disputées"),
        (f"{total_races}", "Grands Prix courus"),
        (f"{first_year}–{last_year}", "période couverte"),
        (f"{circuits['country'].nunique()}", "pays ayant accueilli un GP"),
    ])

    fig1 = _fig_races_per_year(races)
    save_mpl(fig1, "ch1_races_per_year")
    plt.close(fig1)
    html += chart_static(
        "Le calendrier de la F1 a plus que triplé depuis 1950",
        "Nombre de Grands Prix disputés par saison (la crise pétrolière des années 1980, les "
        "faillites d'écuries des années 1990 et la pandémie de 2020 ont chacune interrompu "
        "momentanément l'expansion, avant une reprise rapide)",
        "assets/img/ch1_races_per_year.png",
        SOURCE,
    )

    fig2 = _fig_countries_per_decade(races, circuits)
    save_mpl(fig2, "ch1_countries_per_decade")
    plt.close(fig2)
    html += chart_static(
        "La F1 a conquis deux fois plus de pays qu'en 1950",
        "Nombre de pays distincts ayant accueilli un Grand Prix, par décennie",
        "assets/img/ch1_countries_per_decade.png",
        SOURCE,
    )

    fig3 = _fig_streamgraph(races, circuits)
    save_mpl(fig3, "ch1_streamgraph")
    plt.close(fig3)
    html += chart_static(
        "L'Europe reste le socle du calendrier, mais l'Asie et le Moyen-Orient ont pris le relais de la croissance",
        "Nombre de Grands Prix par continent et par décennie (streamgraph : l'épaisseur de chaque "
        "bande représente le volume de courses, sa ligne de base ondule pour limiter les "
        "distorsions visuelles)",
        "assets/img/ch1_streamgraph.png",
        SOURCE,
        tag="Streamgraph",
    )

    html += chapter_close()
    return html
