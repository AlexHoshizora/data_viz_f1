"""Chapitre 2 - Geographie des circuits."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import plotly.graph_objects as go

from viz_config import ACCENT, FG, FG_DIM, BG, GRID, SEQ_CMAP
from blog_components import chart_static, chart_plotly, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (races.csv, circuits.csv), 1950-2024"

MONTH_NAMES = ["Jan", "Fév", "Mar", "Avr", "Mai", "Jun",
               "Jul", "Aoû", "Sep", "Oct", "Nov", "Déc"]


def _fig_bubble_map(races, circuits):
    merged = races.merge(circuits, on="circuitId", suffixes=("_race", "_circuit"))
    by_circuit = (
        merged.groupby(["circuitId", "name_circuit", "country", "location", "lat", "lng"])
        .size()
        .reset_index(name="n_races")
        .sort_values("n_races", ascending=False)
    )

    fig = go.Figure(
        go.Scattergeo(
            lon=by_circuit["lng"],
            lat=by_circuit["lat"],
            text=by_circuit.apply(
                lambda r: f"{r['name_circuit']} ({r['location']})<br>{int(r['n_races'])} Grands Prix",
                axis=1,
            ),
            hoverinfo="text",
            mode="markers",
            marker=dict(
                size=by_circuit["n_races"],
                sizemode="area",
                sizeref=2.0 * by_circuit["n_races"].max() / (34 ** 2),
                sizemin=3,
                color=by_circuit["n_races"],
                colorscale=SEQ_CMAP,
                line=dict(width=0.5, color=BG),
                colorbar=dict(title="GP courus", thickness=14, len=0.7),
            ),
        )
    )
    fig.update_geos(
        projection_type="natural earth",
        showland=True, landcolor="#262b33",
        showocean=True, oceancolor=BG,
        showcountries=True, countrycolor=GRID,
        showcoastlines=False,
        showframe=False,
        bgcolor=BG,
    )
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=10, b=0))
    return fig


def _fig_top_countries(races, circuits):
    merged = races.merge(circuits, on="circuitId", suffixes=("_race", "_circuit"))
    by_country = merged.groupby("country").size().sort_values(ascending=False).head(12)
    by_country = by_country.sort_values(ascending=True)  # pour barh (plus grand en haut)

    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    colors = ["#3a4048"] * len(by_country)
    colors[-1] = ACCENT
    bars = ax.barh(by_country.index, by_country.values, color=colors, height=0.62)
    ax.set_xlim(0, by_country.values.max() * 1.15)
    ax.set_xlabel("Nombre de Grands Prix accueillis (1950-2024)")
    ax.grid(axis="y", visible=False)

    for b, v in zip(bars, by_country.values):
        ax.annotate(str(v), (v, b.get_y() + b.get_height() / 2), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10, color=FG)

    fig.tight_layout()
    return fig


def _fig_month_rose(races):
    counts = races["date"].dt.month.value_counts().reindex(range(1, 13), fill_value=0)

    n = 12
    theta = np.linspace(0, 2 * np.pi, n, endpoint=False)
    width = 2 * np.pi / n * 0.88
    colors = cm.get_cmap("twilight")(np.linspace(0.02, 0.98, n))

    fig = plt.figure(figsize=(7.2, 7.2))
    ax = fig.add_subplot(projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)

    bars = ax.bar(theta, counts.values, width=width, color=colors, alpha=0.95,
                   edgecolor=BG, linewidth=1.5, zorder=2)

    ax.set_xticks(theta)
    ax.set_xticklabels(MONTH_NAMES, fontsize=10.5)
    ax.set_ylim(0, counts.values.max() * 1.35)
    ax.set_yticks([50, 100, 150])
    ax.set_yticklabels(["50", "100", "150"], fontsize=8, color=FG_DIM)
    ax.set_rlabel_position(18)
    ax.grid(color=GRID, linewidth=0.7)
    ax.spines["polar"].set_color(GRID)

    for ang, v in zip(theta, counts.values):
        if v > 0:
            ax.annotate(str(int(v)), xy=(ang, v), xytext=(ang, v + counts.values.max() * 0.09),
                        ha="center", va="center", fontsize=8.5, color=FG)

    fig.tight_layout()
    return fig


def render(data):
    races = data["races"]
    circuits = data["circuits"]

    html = chapter_open(
        2, "geographie",
        "L'Italie, l'Allemagne et le Royaume-Uni restent les terres historiques de la F1",
        "Malgré sa mondialisation, le championnat reste ancré sur ses circuits historiques "
        "européens. Ce chapitre cartographie 74 ans de Grands Prix à travers le monde, et le "
        "rythme saisonnier de son calendrier.",
    )

    fig_map = _fig_bubble_map(races, circuits)
    html += chart_plotly(
        "Monza, Monaco et Silverstone : les trois circuits les plus courus de l'histoire",
        "Taille et couleur des bulles = nombre de Grands Prix disputés sur chaque circuit "
        "(survolez pour le détail). À lire avec précaution : un circuit récent comme Miami ne "
        "peut mécaniquement pas rivaliser avec un circuit centenaire comme Monza",
        fig_map,
        SOURCE,
        div_id="ch2-map",
    )

    fig_bar = _fig_top_countries(races, circuits)
    save_mpl(fig_bar, "ch2_top_countries")
    plt.close(fig_bar)
    html += chart_static(
        "12 pays concentrent la majorité de l'histoire de la F1",
        "Nombre de Grands Prix accueillis par pays, total 1950-2024",
        "assets/img/ch2_top_countries.png",
        SOURCE,
    )

    fig_rose = _fig_month_rose(races)
    save_mpl(fig_rose, "ch2_month_rose")
    plt.close(fig_rose)
    html += chart_static(
        "La saison de F1 grimpe en puissance au printemps et culmine en juillet",
        "Nombre de Grands Prix disputés par mois du calendrier, cumulé sur 1950-2024 (orientation "
        "polaire adaptée à une donnée cyclique : la coupure hivernale correspond à la trêve "
        "traditionnelle entre deux saisons)",
        "assets/img/ch2_month_rose.png",
        SOURCE,
        tag="Rose chart",
    )

    html += chapter_close()
    return html
