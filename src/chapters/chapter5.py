"""Chapitre 5 - Saisons de legende (domination vs suspense)."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib.pyplot as plt

from viz_config import ACCENT, FG, FG_DIM, QUALITATIVE
from blog_components import chart_static, chapter_open, chapter_close, save_mpl

SOURCE = "Ergast F1 dataset (driver_standings.csv), 1950-2024"


def _final_standings_gap(data):
    ds = data["driver_standings"].merge(data["races"][["raceId", "year", "round"]], on="raceId")
    last_round = ds.groupby("year")["round"].transform("max")
    final = ds[ds["round"] == last_round]
    names = data["drivers"].set_index("driverId")["full_name"]

    top2 = final[final["position"].isin([1, 2])].sort_values(["year", "position"]).copy()
    top2["full_name"] = top2["driverId"].map(names)

    pivot = top2.pivot(index="year", columns="position", values=["points", "full_name"])
    out = pivot.copy()
    out.columns = ["p1_pts", "p2_pts", "p1_name", "p2_name"]
    out["gap"] = out["p1_pts"] - out["p2_pts"]
    out["gap_pct"] = out["gap"] / out["p1_pts"]
    return out.dropna()


def _fig_dominance_vs_suspense(standings):
    dominant = standings.sort_values("gap_pct", ascending=False).head(6)
    tight = standings.sort_values("gap_pct").head(6)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharex=True)

    for ax, subset, title, color in [
        (axes[0], dominant.sort_values("gap_pct"), "Saisons les plus dominées", ACCENT),
        (axes[1], tight.sort_values("gap_pct", ascending=False), "Saisons les plus disputées", "#3a4048"),
    ]:
        labels = [f"{y} — {row.p1_name.split(' ')[-1]}" for y, row in subset.iterrows()]
        bars = ax.barh(labels, subset["gap_pct"] * 100, color=color, height=0.6)
        ax.set_xlabel("Écart au 2e, en % des points du champion")
        ax.set_title(title, loc="left", fontsize=12)
        ax.grid(axis="y", visible=False)
        for b, (y, row) in zip(bars, subset.iterrows()):
            ax.annotate(f"{row.gap_pct*100:.1f}%", (row.gap_pct * 100, b.get_y() + b.get_height() / 2),
                        xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=FG)

    axes[0].set_xlim(0, standings["gap_pct"].max() * 100 * 1.25)
    fig.tight_layout()
    return fig


def _fig_1984_duel(data):
    races_1984 = data["races"][data["races"]["year"] == 1984].sort_values("round")
    ds = data["driver_standings"].merge(races_1984[["raceId", "round"]], on="raceId")
    names = data["drivers"].set_index("driverId")["full_name"]
    ds = ds.copy()
    ds["full_name"] = ds["driverId"].map(names)

    pivot = ds[ds["full_name"].isin(["Niki Lauda", "Alain Prost"])].pivot(
        index="round", columns="full_name", values="points").sort_index()
    rounds = pivot.index.values
    lauda = pivot["Niki Lauda"].values
    prost = pivot["Alain Prost"].values
    diff = lauda - prost

    blue = QUALITATIVE[0]
    fig, ax = plt.subplots(figsize=(9.4, 5.4))
    ax.fill_between(rounds, lauda, prost, where=(diff >= 0), interpolate=True,
                     color=ACCENT, alpha=0.22, zorder=1)
    ax.fill_between(rounds, lauda, prost, where=(diff < 0), interpolate=True,
                     color=blue, alpha=0.22, zorder=1)

    ax.plot(rounds, lauda, color=ACCENT, linewidth=2.4, marker="o", markersize=4.5, zorder=3)
    ax.plot(rounds, prost, color=blue, linewidth=2.4, marker="o", markersize=4.5, zorder=3)

    ax.annotate(f"Niki Lauda — champion\n72,0 points", (rounds[-1], lauda[-1]),
                xytext=(10, 6), textcoords="offset points", fontsize=9.5, color=ACCENT,
                fontweight="bold")
    ax.annotate(f"Alain Prost — 2e\n71,5 points", (rounds[-1], prost[-1]),
                xytext=(10, -14), textcoords="offset points", fontsize=9.5, color=blue,
                fontweight="bold")

    # bascule de tete : dernier moment ou Prost repasse devant Lauda avant le renversement final
    lead_changes = np.where(np.diff(np.sign(diff)) != 0)[0]
    for i in lead_changes:
        ax.axvline(rounds[i + 1], color=FG_DIM, linestyle=":", linewidth=1, zorder=0)

    ax.annotate("Lauda prend la tête\nau 12e des 16 GP",
                xy=(rounds[11], (lauda[11] + prost[11]) / 2), xytext=(rounds[11] - 4, 20),
                fontsize=8.5, color=FG_DIM,
                arrowprops=dict(arrowstyle="-", color=FG_DIM, lw=0.7))

    ax.set_xlabel("Manche de la saison 1984 (sur 16)")
    ax.set_ylabel("Points cumulés")
    ax.set_xlim(1, 16.8)
    ax.set_xticks(rounds)

    fig.tight_layout()
    return fig


def render(data):
    standings = _final_standings_gap(data)

    html = chapter_open(
        5, "saisons",
        "2023 : la saison la plus dominée de l'histoire, 1984 : la plus disputée",
        "Un même nombre de points peut raconter deux histoires opposées : un écrasement sans "
        "appel, ou un duel qui se joue à un demi-point près. En normalisant l'écart au 2e par le "
        "total de points du champion (les barèmes ayant beaucoup changé depuis 1950), on peut "
        "comparer équitablement toutes les saisons entre elles.",
    )

    fig = _fig_dominance_vs_suspense(standings)
    save_mpl(fig, "ch5_dominance_vs_suspense")
    plt.close(fig)
    html += chart_static(
        "Verstappen (2023) a dominé deux fois plus largement que Fangio ou Schumacher en leur temps",
        "Écart de points entre le 1er et le 2e du championnat pilotes en fin de saison, exprimé en "
        "% des points du champion. À l'inverse, Niki Lauda n'a devancé Alain Prost que de 0,5 "
        "point en 1984 — la saison la plus indécise de l'histoire",
        "assets/img/ch5_dominance_vs_suspense.png",
        SOURCE,
    )

    fig2 = _fig_1984_duel(data)
    save_mpl(fig2, "ch5_1984_duel")
    plt.close(fig2)
    html += chart_static(
        "16 courses, un seul demi-point d'écart : le duel Lauda-Prost de 1984 en détail",
        "Points cumulés manche par manche (zone colorée = qui est en tête à cet instant de la "
        "saison). Prost a mené pendant onze des seize courses avant que Lauda ne renverse la "
        "situation lors des cinq dernières manches",
        "assets/img/ch5_1984_duel.png",
        SOURCE,
        tag="Race chart",
    )

    html += chapter_close()
    return html
