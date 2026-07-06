"""Chapitre 3 - Pilotes legendaires (classement all-time)."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import seaborn as sns

from viz_config import ACCENT, ACCENT_SOFT, FG, FG_DIM, GRID, QUALITATIVE, SEQ_CMAP
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (results.csv, qualifying.csv), 1950-2024"


def _fig_top_wins(results):
    wins = (
        results[results["positionOrder"] == 1]
        .groupby("full_name")
        .size()
        .sort_values(ascending=False)
        .head(15)
        .sort_values(ascending=True)
    )

    fig, ax = plt.subplots(figsize=(8.4, 6.4))
    colors = ["#3a4048"] * len(wins)
    colors[-1] = ACCENT
    ax.hlines(wins.index, 0, wins.values, color=colors, linewidth=2.2, zorder=2)
    ax.scatter(wins.values, wins.index, color=colors, s=90, zorder=3)

    ax.set_xlim(0, wins.values.max() * 1.15)
    ax.set_xlabel("Victoires en Grand Prix (1950-2024)")
    ax.grid(axis="y", visible=False)

    for v, name in zip(wins.values, wins.index):
        ax.annotate(str(v), (v, name), xytext=(9, 0), textcoords="offset points",
                    va="center", fontsize=10, color=FG)

    fig.tight_layout()
    return fig


def _fig_small_multiples(results):
    top5 = (
        results[results["positionOrder"] == 1]
        .groupby(["driverId", "full_name"])
        .size()
        .sort_values(ascending=False)
        .head(5)
    )
    driver_ids = [d for d, _ in top5.index]
    names = {d: n for d, n in top5.index}

    wins_by_year = {}
    for did in driver_ids:
        w = results[(results["driverId"] == did) & (results["positionOrder"] == 1)]
        by_year = w.groupby("year").size().sort_index()
        years = np.arange(by_year.index.min(), 2025)
        cum = by_year.reindex(years, fill_value=0).cumsum()
        wins_by_year[did] = cum

    fig, axes = plt.subplots(1, 5, figsize=(14, 3.6), sharey=True)
    for ax, did in zip(axes, driver_ids):
        for other in driver_ids:
            s = wins_by_year[other]
            ax.plot(s.index, s.values, color="#3a4048", linewidth=1.3, zorder=1)
        s = wins_by_year[did]
        ax.plot(s.index, s.values, color=ACCENT_SOFT, linewidth=2.4, zorder=2)
        ax.set_title(names[did].split(" ")[-1], fontsize=11, color=FG)
        ax.set_xlim(1978, 2024)
        ax.set_xticks([1980, 2000, 2020])
        ax.grid(axis="x", visible=False)

    axes[0].set_ylabel("Victoires cumulées")
    fig.tight_layout()
    return fig


def _fig_poles_vs_wins(results, qualifying):
    wins_all = results[results["positionOrder"] == 1].groupby("driverId").size()
    top10_ids = wins_all.sort_values(ascending=False).head(10).index

    starts = results.groupby("driverId").size()
    poles = qualifying[qualifying["position"] == 1].groupby("driverId").size()
    debut = results.groupby("driverId")["year"].min()
    names = results.groupby("driverId")["full_name"].first()

    df = pd.DataFrame({"starts": starts, "debut": debut, "wins": wins_all}).join(
        pd.DataFrame({"poles": poles})).fillna(0)
    df = df.loc[top10_ids].copy()
    df["full_name"] = df.index.map(names)
    df["pre_1994"] = df["debut"] < 1994

    def decade_label(y):
        d = int(y) // 10 * 10
        return f"Début {d}s"

    df["cohort"] = df["debut"].apply(decade_label)
    cohorts = sorted(df["cohort"].unique())
    color_map = {c: QUALITATIVE[i % len(QUALITATIVE)] for i, c in enumerate(cohorts)}

    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    size_ref = 900 / df["starts"].max()
    for c in cohorts:
        for pre, ls in [(False, "-"), (True, "--")]:
            sub = df[(df["cohort"] == c) & (df["pre_1994"] == pre)]
            if sub.empty:
                continue
            ax.scatter(sub["poles"], sub["wins"], s=sub["starts"] * size_ref, color=color_map[c],
                       alpha=0.8, edgecolor=FG_DIM, linewidth=0.9, linestyle=ls, zorder=2)

    custom_offsets = {"Mansell": (11, 14), "Stewart": (11, -2), "Lauda": (11, -18)}
    for _, row in df.iterrows():
        surname = row["full_name"].split(" ")[-1]
        off = custom_offsets.get(surname, (9, 7))
        ax.annotate(surname, (row["poles"], row["wins"]),
                    xytext=off, textcoords="offset points", fontsize=9, color=FG)

    max_v = max(df["poles"].max(), df["wins"].max()) * 1.12
    ax.plot([0, max_v], [0, max_v], color=GRID, linestyle=":", linewidth=1, zorder=1)
    ax.annotate("plus de victoires\nque de poles", (max_v * 0.32, max_v * 0.5), fontsize=8,
                color=FG_DIM, ha="center")

    ax.set_xlabel("Nombre de poles position")
    ax.set_ylabel("Nombre de victoires")
    ax.set_xlim(-5, max_v)
    ax.set_ylim(-5, max_v)

    from matplotlib.lines import Line2D
    cohort_handles = [
        Line2D([0], [0], marker="o", linestyle="none", markersize=8,
               markerfacecolor=color_map[c], markeredgecolor="none", label=c)
        for c in cohorts
    ]
    cohort_handles.append(
        Line2D([0], [0], marker="o", linestyle="none", markersize=8, markerfacecolor="none",
               markeredgecolor=FG_DIM, markeredgewidth=1.4, label="Poles non recensées\n(début avant 1994)")
    )
    ax.legend(handles=cohort_handles, loc="upper left", fontsize=8.2,
              title="Début de carrière", title_fontsize=8, frameon=False, labelspacing=1.0)

    fig.tight_layout()
    return fig


def _fig_wins_beeswarm(results):
    wins = (
        results[results["positionOrder"] == 1]
        .groupby(["driverId", "full_name"])
        .size()
        .reset_index(name="wins")
    )
    wins["log_wins"] = np.log10(wins["wins"])

    fig, ax = plt.subplots(figsize=(9.4, 3.4))
    palette = cm.get_cmap(SEQ_CMAP)(wins["log_wins"] / wins["log_wins"].max())
    sns.swarmplot(x=wins["log_wins"], ax=ax, size=4.2, palette=list(palette),
                  hue=wins.index, legend=False, zorder=2)

    tick_vals = [1, 2, 5, 10, 25, 50, 100]
    ax.set_xticks(np.log10(tick_vals))
    ax.set_xticklabels([str(v) for v in tick_vals])
    ax.set_xlabel("Nombre de victoires en carrière (échelle logarithmique)")
    ax.set_yticks([])

    top = wins.sort_values("wins", ascending=False).head(4).sort_values("log_wins")
    offsets = [46, 30, 46, 30]
    for (_, row), off in zip(top.iterrows(), offsets):
        ax.annotate(row["full_name"].split(" ")[-1], (row["log_wins"], 0),
                    xytext=(0, off), textcoords="offset points", ha="center", fontsize=8.5,
                    color=FG, arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.7))

    n_one_win = (wins["wins"] == 1).sum()
    ax.text(0.02, -0.32, f"{n_one_win} pilotes n'ont gagné qu'une seule course sur toute leur carrière",
            transform=ax.transAxes, fontsize=8.5, color=FG_DIM, ha="left")

    fig.tight_layout()
    return fig


def render(data, results):
    qualifying = data["qualifying"]

    total_drivers = data["drivers"]["driverId"].nunique()
    winners = results[results["positionOrder"] == 1]["driverId"].nunique()

    html = chapter_open(
        3, "pilotes",
        "Hamilton et Schumacher se partagent le sommet de l'histoire de la F1",
        f"Sur {total_drivers} pilotes ayant disputé au moins un Grand Prix depuis 1950, seuls "
        f"{winners} ont goûté à la victoire. Ce chapitre dresse le portrait statistique des plus "
        "grands champions du sport.",
    )

    fig1 = _fig_top_wins(results)
    save_mpl(fig1, "ch3_top_wins")
    plt.close(fig1)
    html += chart_static(
        "Le top 15 des vainqueurs tient en deux générations : Prost/Senna, puis Schumacher/Hamilton",
        "Nombre total de victoires en Grand Prix, 1950-2024",
        "assets/img/ch3_top_wins.png",
        SOURCE,
    )

    fig2 = _fig_small_multiples(results)
    save_mpl(fig2, "ch3_small_multiples")
    plt.close(fig2)
    html += chart_static(
        "Hamilton et Verstappen : deux trajectoires de domination très différentes",
        "Victoires cumulées par année de carrière pour les 5 plus grands vainqueurs (courbe rouge "
        "= pilote du panneau, gris = les 4 autres pour comparaison, afin d'éviter l'effet spaghetti)",
        "assets/img/ch3_small_multiples.png",
        SOURCE,
    )

    fig3 = _fig_poles_vs_wins(results, qualifying)
    save_mpl(fig3, "ch3_poles_vs_wins")
    plt.close(fig3)
    html += chart_static(
        "Hamilton domine sur les deux tableaux, pole position et victoire",
        "Top 10 des vainqueurs de l'histoire. Taille des bulles = nombre de courses disputées en "
        "carrière ; contour pointillé = pilote ayant débuté avant 1994, pour qui les poles "
        "antérieures à cette date ne sont pas recensées dans le jeu de données",
        "assets/img/ch3_poles_vs_wins.png",
        SOURCE,
        tag="Bubble chart",
    )

    fig4 = _fig_wins_beeswarm(results)
    save_mpl(fig4, "ch3_wins_beeswarm")
    plt.close(fig4)
    html += chart_static(
        "Gagner en F1 est rarissime : la moitié des vainqueurs n'ont gagné qu'une ou deux fois",
        "Chaque point est un pilote vainqueur d'au moins un Grand Prix, positionné selon son "
        "total de victoires en carrière (échelle logarithmique, sans quoi les 105 victoires "
        "d'Hamilton écraseraient tous les autres points)",
        "assets/img/ch3_wins_beeswarm.png",
        SOURCE,
        tag="Beeswarm",
    )

    html += chapter_close()
    return html
