"""Chapitre 8 - Fiabilite et abandons au fil du temps."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib.pyplot as plt

from viz_config import ACCENT, FG, FG_DIM, QUALITATIVE
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (results.csv, status.csv), 1950-2024"

ENGINE = {"Engine", "Turbo", "Fuel system", "Ignition", "Oil leak", "Overheating",
          "Fuel pressure", "Fuel pump", "Water leak", "Oil pressure", "Water pump"}
MECH = {"Gearbox", "Transmission", "Clutch", "Suspension", "Brakes", "Electrical",
        "Hydraulics", "Throttle", "Wheel", "Steering", "Driveshaft", "Exhaust",
        "Differential", "Radiator", "Fuel leak", "Wheel rim", "Halfshaft", "Battery", "Alternator"}
CRASH = {"Accident", "Collision", "Spun off", "Collision damage"}

CATS = ["Classé (arrivée)", "Moteur", "Mécanique/transmission", "Accident/sortie de piste", "Autre"]


def _categorize(status, classified):
    if classified:
        return CATS[0]
    if status in ENGINE:
        return CATS[1]
    if status in MECH:
        return CATS[2]
    if status in CRASH:
        return CATS[3]
    return CATS[4]


def _prep(results):
    r = results[results["grid"] > 0].copy()
    classified = r["status"].str.match(r"^(Finished|\+\d+ Laps?)$")
    r["classified"] = classified
    r["cat"] = [
        _categorize(s, c) for s, c in zip(r["status"], classified)
    ]
    r["decade"] = (r["year"] // 10) * 10
    return r


def _fig_finish_rate(r):
    rate = r.groupby("decade")["classified"].mean() * 100
    labels = [f"{d}s" for d in rate.index]

    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    colors = [ACCENT if d == rate.index.max() else "#3a4048" for d in rate.index]
    bars = ax.bar(labels, rate.values, color=colors, width=0.6)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% de voitures classées à l'arrivée")
    ax.grid(axis="x", visible=False)
    for b, v in zip(bars, rate.values):
        ax.annotate(f"{v:.0f}%", (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=10, color=FG)
    ax.annotate("Ère turbo :\nmoteurs peu fiables", xy=(3, rate.values[3]), xytext=(3.3, 58),
                fontsize=8.5, color=FG_DIM, ha="left",
                arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.8))
    fig.tight_layout()
    return fig


def _fig_composition(r):
    comp = r.groupby(["decade", "cat"]).size().unstack(fill_value=0)
    comp = comp.reindex(columns=CATS, fill_value=0)
    comp_pct = comp.div(comp.sum(axis=1), axis=0) * 100

    colors = ["#3a4048", QUALITATIVE[5], QUALITATIVE[1], QUALITATIVE[0], QUALITATIVE[7]]

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.stackplot(comp_pct.index, [comp_pct[c] for c in CATS], labels=CATS, colors=colors, alpha=0.92)
    ax.set_ylim(0, 100)
    ax.set_xlim(comp_pct.index.min(), comp_pct.index.max())
    ax.set_ylabel("% des voitures au départ")
    ax.set_xticks(comp_pct.index)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, fontsize=8.5, frameon=False)
    fig.tight_layout()
    return fig


def _fig_waffle(r):
    rate = r.groupby("decade")["classified"].mean() * 100
    pairs = [(1980, rate.loc[1980]), (2020, rate.loc[2020])]

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.8))
    for ax, (decade, rate_val) in zip(axes, pairs):
        n_filled = int(round(rate_val))
        xs, ys, colors = [], [], []
        for i in range(100):
            row, col = divmod(i, 10)
            xs.append(col)
            ys.append(9 - row)
            colors.append(ACCENT if i < n_filled else "#262b33")
        ax.scatter(xs, ys, c=colors, s=195, marker="s", linewidths=0)
        ax.set_xlim(-0.8, 9.8)
        ax.set_ylim(-0.8, 9.8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{decade}s", fontsize=13, color=FG, fontweight="bold", pad=14)
        ax.text(4.5, -1.6, f"{rate_val:.0f} classées sur 100 partants", ha="center",
                fontsize=9.5, color=FG_DIM)

    fig.tight_layout()
    return fig


def render(data, results):
    r = _prep(results)

    html = chapter_open(
        8, "fiabilite",
        "En 2020, une F1 a près de 6 fois moins de risques de tomber en panne qu'en 1990",
        "Course après course, la fiabilité mécanique s'est imposée comme un enjeu de championnat à "
        "part entière. Ce chapitre retrace l'évolution des abandons et de leurs causes, et ce "
        "qu'elle révèle des défis techniques de chaque époque.",
    )

    fig1 = _fig_finish_rate(r)
    save_mpl(fig1, "ch8_finish_rate")
    plt.close(fig1)
    html += chart_static(
        "Le taux de classement a progressé de 44% à 86% depuis les années 1980",
        "Part des voitures ayant pris le départ et classées à l'arrivée, par décennie (le creux des "
        "années 1980 correspond à l'ère des moteurs turbocompressés, puissants mais peu fiables)",
        "assets/img/ch8_finish_rate.png",
        SOURCE,
    )

    fig2 = _fig_composition(r)
    save_mpl(fig2, "ch8_composition")
    plt.close(fig2)
    html += chart_static(
        "Les pannes moteur et mécaniques se sont effondrées ; les accidents, eux, ont peu bougé",
        "Composition des issues de course (départs), par décennie",
        "assets/img/ch8_composition.png",
        SOURCE,
    )

    fig3 = _fig_waffle(r)
    save_mpl(fig3, "ch8_waffle")
    plt.close(fig3)
    html += chart_static(
        "44 voitures sur 100 terminaient la course en 1980 ; elles sont 86 aujourd'hui",
        "Chaque carré représente 1% des voitures ayant pris le départ, colorées si classées à l'arrivée",
        "assets/img/ch8_waffle.png",
        SOURCE,
        tag="Waffle chart",
    )

    html += chapter_close()
    return html
