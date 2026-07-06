"""Charte graphique commune (matplotlib/seaborn + plotly) pour tous les chapitres.

Respecte les regles du cours : palette qualitative limitee et daltonien-friendly
(Okabe-Ito), colormap sequentielle perceptuellement uniforme (viridis), pas de
couleurs "sans sens", fond coherent avec le site, grilles discretes.
"""

import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.io as pio
import plotly.graph_objects as go

BG = "#1b1f26"
FG = "#e8eaed"
FG_DIM = "#a6acb8"
GRID = "#33383f"
ACCENT = "#e10600"
ACCENT_SOFT = "#ff4d42"

# Palette qualitative Okabe-Ito (colorblind-safe), 8 couleurs max recommandees.
QUALITATIVE = ["#56B4E9", "#E69F00", "#009E73", "#CC79A7",
               "#0072B2", "#D55E00", "#F0E442", "#999999"]

SEQ_CMAP = "viridis"
DIV_CMAP = "PuOr"  # divergente, sure pour daltoniens (evite rouge/vert)

# Couleurs reelles des ecuries, reutilisees sur tous les graphiques qui les representent.
TEAM_COLORS = {
    "Ferrari": "#E8002D",
    "McLaren": "#FF8700",
    "Mercedes": "#00D7B6",
    "Red Bull": "#1E3A8A",
    "Williams": "#3FBFEA",
    "Lotus": "#15915E",
}
TEAM_COLOR_FALLBACKS = ["#C9A227", "#F2C744", "#F596C8", "#9A8C98", "#8C6AE2"]


def team_palette(team_names):
    """Associe une couleur a chaque ecurie de team_names : couleur reelle si connue,
    sinon une couleur de secours distincte (cycle stable, sans repetition immediate)."""
    palette = {}
    fallback_i = 0
    for name in team_names:
        if name in palette:
            continue
        if name in TEAM_COLORS:
            palette[name] = TEAM_COLORS[name]
        else:
            palette[name] = TEAM_COLOR_FALLBACKS[fallback_i % len(TEAM_COLOR_FALLBACKS)]
            fallback_i += 1
    return palette


def apply_mpl_style():
    mpl.use("Agg")
    sns.set_theme(style="whitegrid")
    mpl.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.edgecolor": GRID,
        "axes.labelcolor": FG_DIM,
        "text.color": FG,
        "xtick.color": FG_DIM,
        "ytick.color": FG_DIM,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "axes.grid": True,
        "font.size": 12,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "legend.frameon": False,
        "patch.edgecolor": "none",
        "patch.force_edgecolor": False,
        "figure.dpi": 100,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    })


def register_plotly_theme():
    template = go.layout.Template(
        layout=dict(
            paper_bgcolor=BG,
            plot_bgcolor=BG,
            font=dict(color=FG, family="Segoe UI, Arial, sans-serif", size=13),
            colorway=QUALITATIVE,
            xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
            yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
            margin=dict(l=60, r=30, t=30, b=50),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
            hoverlabel=dict(bgcolor=BG, font=dict(color=FG)),
        )
    )
    pio.templates["f1blog"] = template
    pio.templates.default = "f1blog"


apply_mpl_style()
register_plotly_theme()
