"""Chapitre 9 - Conclusion et synthese."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from viz_config import ACCENT, FG, FG_DIM, GRID, QUALITATIVE
from blog_components import chart_static, stat_grid, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (agrégation de tous les chapitres précédents), 1950-2024"

AXES = ["Mondialisation", "Fiabilité", "Avantage\nde la pole", "Domination\ndu leader", "Diversité\ndes vainqueurs"]
SELECTED_DECADES = [1960, 1980, 2000, 2020]


def _era_metrics(data, results):
    races = data["races"]
    circuits = data["circuits"]

    merged = races.merge(circuits[["circuitId", "country"]], on="circuitId")
    merged["decade"] = (merged["year"] // 10) * 10
    mondial = merged.groupby("decade")["country"].nunique()

    rr = results[results["grid"] > 0].copy()
    rr["classified"] = rr["status"].str.match(r"^(Finished|\+\d+ Laps?)$")
    rr["decade"] = (rr["year"] // 10) * 10
    fiab = rr.groupby("decade")["classified"].mean() * 100

    pole = rr[rr["grid"] == 1]
    poleadv = pole.groupby("decade").apply(lambda g: (g["positionOrder"] == 1).mean() * 100, include_groups=False)

    ds = data["driver_standings"].merge(races[["raceId", "year", "round"]], on="raceId")
    last_round = ds.groupby("year")["round"].transform("max")
    final = ds[ds["round"] == last_round]
    top2 = final[final["position"].isin([1, 2])].sort_values(["year", "position"])
    piv = top2.pivot(index="year", columns="position", values="points")
    piv.columns = ["p1", "p2"]
    piv["gap_pct"] = (piv["p1"] - piv["p2"]) / piv["p1"] * 100
    piv["decade"] = (piv.index // 10) * 10
    domination = piv.groupby("decade")["gap_pct"].mean()

    winners = results[results["positionOrder"] == 1].copy()
    winners["decade"] = (winners["year"] // 10) * 10
    diversity = winners.groupby("decade").apply(
        lambda g: g["driverId"].nunique() / g["raceId"].nunique() * 100, include_groups=False)

    df = pd.concat(
        {"Mondialisation": mondial, "Fiabilité": fiab, "Avantage\nde la pole": poleadv,
         "Domination\ndu leader": domination, "Diversité\ndes vainqueurs": diversity},
        axis=1,
    )
    normalized = (df - df.min()) / (df.max() - df.min()) * 100
    return normalized


def _fig_era_radar(normalized):
    n = len(AXES)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    fig = plt.figure(figsize=(7.6, 7.6))
    ax = fig.add_subplot(projection="polar")
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    colors = [QUALITATIVE[4], QUALITATIVE[1], QUALITATIVE[0], ACCENT]
    for decade, color in zip(SELECTED_DECADES, colors):
        values = normalized.loc[decade, AXES].tolist()
        values += values[:1]
        lw = 3 if decade == 2020 else 2
        ax.plot(angles, values, color=color, linewidth=lw, label=f"{decade}s", zorder=3)
        ax.fill(angles, values, color=color, alpha=0.06, zorder=2)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(AXES, fontsize=10)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels(["25", "50", "75", "100"], fontsize=7.5, color=FG_DIM)
    ax.grid(color=GRID, linewidth=0.7)
    ax.spines["polar"].set_color(GRID)
    ax.legend(loc="upper right", bbox_to_anchor=(1.28, 1.1), fontsize=9.5, frameon=False)

    fig.tight_layout()
    return fig


def render(data, results):
    total_races = len(data["races"])
    total_drivers = data["drivers"]["driverId"].nunique()
    total_countries = data["circuits"]["country"].nunique()
    hamilton_wins = (results[results["positionOrder"] == 1]["full_name"] == "Lewis Hamilton").sum()

    html = chapter_open(
        9, "conclusion",
        "74 ans d'histoire en huit chapitres : ce que racontent vraiment les chiffres",
        "",
    )

    html += stat_grid([
        (f"{total_races}", "Grands Prix courus depuis 1950"),
        (f"{total_drivers}", "pilotes engagés"),
        (f"{total_countries}", "pays visités par le championnat"),
        (f"{hamilton_wins}", "victoires pour le recordman Lewis Hamilton"),
    ])

    html += (
        "<p>Au terme de ce parcours dans les données de la Formule 1, quelques fils conducteurs "
        "se dégagent. La F1 s'est <strong>mondialisée</strong> (chapitres 1 et 2) sans jamais "
        "renier ses racines européennes. Elle a produit des <strong>dynasties</strong> "
        "(chapitres 3 et 4) dont l'ampleur varie énormément selon les époques, mais dont la "
        "récurrence — Ferrari en tête — traverse les décennies. Le <strong>suspense</strong> "
        "d'un championnat (chapitre 5) ne dépend pas de l'époque considérée : on trouve des "
        "saisons écrasées et des saisons ultra-disputées à tout moment de l'histoire.</p>"

        "<p>Sur la piste, la <strong>qualification</strong> (chapitre 6) pèse de plus en plus "
        "lourd dans le résultat final, et la <strong>fiabilité</strong> mécanique (chapitre 8) "
        "s'est spectaculairement améliorée, déplaçant le risque principal de la mécanique vers "
        "le pilotage et les accidents. Même les <strong>arrêts aux stands</strong> (chapitre 7) "
        "reflètent cette quête de régularité plus que de vitesse pure.</p>"
    )

    normalized = _era_metrics(data, results)
    fig = _fig_era_radar(normalized)
    save_mpl(fig, "ch9_era_radar")
    plt.close(fig)
    html += chart_static(
        "Chaque ère de la F1 a sa propre signature statistique",
        "Cinq indicateurs normalisés (0 = décennie la plus faible, 100 = décennie la plus forte), "
        "comparés sur quatre décennies représentatives : les années 2020 combinent fiabilité et "
        "domination record avec la plus faible diversité de vainqueurs, quand les années 1980, en "
        "miroir, étaient l'époque la plus imprévisible de l'histoire du championnat",
        "assets/img/ch9_era_radar.png",
        SOURCE,
        tag="Radar de synthèse",
    )

    html += (
        '<div class="insight">'
        "<strong>Limites des données :</strong> ce blog s'appuie sur le jeu de données public "
        "Ergast (1950-2024). Certaines séries sont incomplètes par construction — les temps de "
        "qualification ne remontent qu'à 1994, les arrêts aux stands qu'à 2011 — et ces limites "
        "ont été signalées explicitement à chaque fois qu'elles affectaient une comparaison."
        "</div>"
    )

    html += chapter_close()
    return html
