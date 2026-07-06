"""Chapitre 4 - Dynasties et rivalites des ecuries."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from viz_config import FG, FG_DIM, SEQ_CMAP, BG, team_palette
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (constructor_standings.csv, constructors.csv), 1958-2024"

LOTUS_GROUP = {"Team Lotus", "Lotus-Climax", "Lotus-Ford"}
MAIN_TEAMS = ["Ferrari", "McLaren", "Williams", "Mercedes", "Red Bull", "Lotus"]


def _champions_by_year(data):
    cs = data["constructor_standings"].merge(data["races"][["raceId", "year", "round"]], on="raceId")
    last_round = cs.groupby("year")["round"].transform("max")
    final = cs[cs["round"] == last_round]
    champs = final[final["position"] == 1].merge(
        data["constructors"][["constructorId", "name"]], on="constructorId")
    champs = champs.sort_values("year")[["year", "name"]].reset_index(drop=True)
    champs["team"] = champs["name"].apply(lambda n: "Lotus" if n in LOTUS_GROUP else n)
    champs["cohort"] = champs["team"].apply(lambda t: t if t in MAIN_TEAMS else "Autre écurie")
    return champs


def _fig_timeline(champs):
    cats = MAIN_TEAMS + ["Autre écurie"]
    color_map = team_palette(MAIN_TEAMS)
    color_map["Autre écurie"] = "#5a616d"

    STRIP_TOP = 0.28
    fig, ax = plt.subplots(figsize=(11, 3.4))
    for _, row in champs.iterrows():
        ax.bar(row["year"], STRIP_TOP, width=1.0, color=color_map[row["cohort"]], align="edge",
               edgecolor=BG, linewidth=0.6, zorder=2)

    # runs consecutifs >= 3 ans du meme cohort -> etiquette au-dessus, etagee pour eviter les collisions
    years = champs["year"].values
    cohorts = champs["cohort"].values
    runs = []
    run_start = 0
    for i in range(1, len(cohorts) + 1):
        if i == len(cohorts) or cohorts[i] != cohorts[run_start]:
            if i - run_start >= 3 and cohorts[run_start] != "Autre écurie":
                runs.append((years[run_start], years[i - 1], cohorts[run_start]))
            run_start = i

    label_levels = [0.55, 0.85]
    for idx, (y0, y1, team) in enumerate(runs):
        mid = (y0 + y1) / 2
        level = label_levels[idx % 2]
        ax.plot([mid, mid], [STRIP_TOP, level - 0.05], color=FG_DIM, linewidth=0.8, zorder=1)
        ax.annotate(f"{team}\n{y0}-{y1}", (mid, level), ha="center", va="bottom",
                    fontsize=9, color=FG, fontweight="bold")

    ax.set_ylim(0, 1.05)
    ax.set_yticks([])
    ax.set_xlim(champs["year"].min(), champs["year"].max() + 1)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel("")

    handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[c]) for c in cats]
    ax.legend(handles, cats, loc="upper center", bbox_to_anchor=(0.5, -0.08),
              ncol=len(cats), fontsize=8.5, frameon=False, handlelength=1.1, handleheight=1.1)

    fig.tight_layout()
    return fig


def _fig_heatmap_decade(champs):
    champs = champs.copy()
    champs["decade"] = (champs["year"] // 10) * 10
    top_teams = champs["team"].value_counts().head(9).index.tolist()
    champs["team_grouped"] = champs["team"].apply(lambda t: t if t in top_teams else "Autres")
    pivot = (
        champs.groupby(["team_grouped", "decade"]).size().unstack(fill_value=0)
    )
    order = pivot.sum(axis=1).sort_values(ascending=False).index
    pivot = pivot.loc[order]
    pivot.columns = [f"{int(c)}s" for c in pivot.columns]

    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    sns.heatmap(pivot, cmap=SEQ_CMAP, annot=True, fmt="d", cbar_kws={"label": "Titres constructeurs"},
                linewidths=0.6, linecolor=BG, ax=ax, annot_kws={"fontsize": 9})
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(axis="both", labelsize=9.5)
    plt.yticks(rotation=0)
    fig.tight_layout()
    return fig


BUMP_TEAMS = ["Ferrari", "McLaren", "Williams", "Mercedes", "Red Bull", "Lotus", "Brabham", "Renault"]
MAX_RANK = 20


def _fig_bump_chart(data):
    cs = data["constructor_standings"].merge(data["races"][["raceId", "year", "round"]], on="raceId")
    last_round = cs.groupby("year")["round"].transform("max")
    final = cs[cs["round"] == last_round].merge(
        data["constructors"][["constructorId", "name"]], on="constructorId")
    final["team"] = final["name"].apply(lambda n: "Lotus" if n in LOTUS_GROUP else n)
    final["decade"] = (final["year"] // 10) * 10

    pts = final.groupby(["decade", "team"])["points"].sum().reset_index()
    pts["rank"] = pts.groupby("decade")["points"].rank(ascending=False, method="first")
    pivot = pts.pivot(index="team", columns="decade", values="rank")
    pivot = pivot.where(pivot <= MAX_RANK)

    decades = pivot.columns.values
    color_map = team_palette(BUMP_TEAMS)

    fig, ax = plt.subplots(figsize=(9.4, 6.2))
    for team in BUMP_TEAMS:
        y = pivot.loc[team, decades].values.astype(float)
        ax.plot(decades, y, marker="o", markersize=7, linewidth=2.4,
                color=color_map[team], zorder=3, solid_capstyle="round")

        valid = ~np.isnan(y)
        if valid.any():
            first_i = np.argmax(valid)
            last_i = len(y) - 1 - np.argmax(valid[::-1])
            ax.annotate(team, (decades[first_i], y[first_i]), xytext=(-10, 0),
                        textcoords="offset points", ha="right", va="center",
                        fontsize=9, color=color_map[team], fontweight="bold")
            ax.annotate(team, (decades[last_i], y[last_i]), xytext=(10, 0),
                        textcoords="offset points", ha="left", va="center",
                        fontsize=9, color=color_map[team], fontweight="bold")

    ax.set_ylim(MAX_RANK + 1.5, 0)
    ax.set_yticks([1, 3, 5, 10, 15, 20])
    ax.set_ylabel("Rang au classement constructeurs de la décennie (1 = meilleur)")
    ax.set_xticks(decades)
    ax.set_xticklabels([f"{int(d)}s" for d in decades])
    ax.set_xlim(decades.min() - 6, decades.max() + 6)
    ax.grid(axis="x", visible=False)

    fig.tight_layout()
    return fig


def render(data):
    champs = _champions_by_year(data)
    n_titles_ferrari = (champs["team"] == "Ferrari").sum()

    html = chapter_open(
        4, "ecuries",
        "Six écuries se sont partagé 60 des 67 titres constructeurs depuis 1958",
        "Derrière les pilotes, ce sont des écuries qui bâtissent des dynasties : des périodes de "
        "domination technique qui durent parfois une décennie entière. Ce chapitre retrace ces "
        f"règnes — {n_titles_ferrari} titres pour Ferrari à elle seule, répartis sur six décennies "
        "différentes.",
    )

    fig1 = _fig_timeline(champs)
    save_mpl(fig1, "ch4_timeline")
    plt.close(fig1)
    html += chart_static(
        "Ferrari, Williams, McLaren, puis Red Bull et Mercedes : quatre ères bien distinctes",
        "Écurie championne du monde des constructeurs, année par année (1958-2024)",
        "assets/img/ch4_timeline.png",
        SOURCE,
    )

    fig2 = _fig_heatmap_decade(champs)
    save_mpl(fig2, "ch4_heatmap")
    plt.close(fig2)
    html += chart_static(
        "Ferrari est la seule écurie titrée sur six décennies différentes",
        "Nombre de titres constructeurs par décennie et par écurie",
        "assets/img/ch4_heatmap.png",
        SOURCE,
    )

    fig3 = _fig_bump_chart(data)
    save_mpl(fig3, "ch4_bump")
    plt.close(fig3)
    html += chart_static(
        "Ferrari n'a jamais quitté le top 3 des écuries, décennie après décennie",
        "Rang de chaque écurie au classement constructeurs cumulé de la décennie (rang 1 = la "
        "meilleure écurie de la décennie ; lignes interrompues = écurie absente ou hors du top 20)",
        "assets/img/ch4_bump.png",
        SOURCE,
        tag="Bump chart",
    )

    html += chapter_close()
    return html
