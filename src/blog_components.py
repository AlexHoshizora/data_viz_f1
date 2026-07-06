"""Petits helpers pour generer les blocs HTML du blog (charte : titre = message,
sous-titre optionnel, source toujours citee)."""

from pathlib import Path
import plotly.io as pio

IMG_DIR = Path(__file__).resolve().parent.parent / "blog" / "assets" / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)

_plotly_js_included = False


def save_mpl(fig, name):
    """Sauvegarde une figure matplotlib en PNG haute resolution."""
    path = IMG_DIR / f"{name}.png"
    fig.savefig(path)
    return f"assets/img/{name}.png"


def chart_static(title, subtitle, img_rel_path, source, alt="", tag=None):
    tag_html = f'<div class="chart-tag">{tag}</div>' if tag else ""
    return f"""
    <figure class="chart">
      {tag_html}
      <div class="chart-title">{title}</div>
      <div class="chart-sub">{subtitle}</div>
      <img src="{img_rel_path}" alt="{alt or title}">
      <figcaption class="source">Source : {source}</figcaption>
    </figure>
    """


def chart_plotly(title, subtitle, fig, source, div_id, tag=None):
    global _plotly_js_included
    include_js = "cdn" if not _plotly_js_included else False
    _plotly_js_included = True
    html_div = pio.to_html(
        fig,
        include_plotlyjs=include_js,
        full_html=False,
        div_id=div_id,
        config={"displayModeBar": False, "responsive": True},
    )
    tag_html = f'<div class="chart-tag">{tag}</div>' if tag else ""
    return f"""
    <figure class="chart">
      {tag_html}
      <div class="chart-title">{title}</div>
      <div class="chart-sub">{subtitle}</div>
      <div class="plotly-embed">{html_div}</div>
      <figcaption class="source">Source : {source}</figcaption>
    </figure>
    """


def insight(text):
    return f'<div class="insight">{text}</div>'


def pull_quote(text):
    return f'<div class="pull-quote">{text}</div>'


def stat_grid(stats):
    """stats: liste de tuples (valeur, label)"""
    cards = "".join(
        f'<div class="stat-card"><span class="num">{v}</span><span class="label">{l}</span></div>'
        for v, l in stats
    )
    return f'<div class="stat-grid">{cards}</div>'


def chapter_open(num, anchor, title, standfirst):
    return f"""
    <section class="chapter" id="{anchor}">
      <div class="ghost-num">{num:02d}</div>
      <div class="chapter-num">Chapitre {num}</div>
      <h2>{title}</h2>
      <p class="standfirst">{standfirst}</p>
    """


def chapter_close():
    return "</section>"
