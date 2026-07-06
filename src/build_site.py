"""Assemble le blog complet : genere tous les graphiques et ecrit blog/index.html."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import viz_config  # noqa: F401 (applique le style global)
from data_loader import load_all, results_full
from chapters import (
    chapter1, chapter2, chapter3, chapter4, chapter5,
    chapter6, chapter7, chapter8, chapter9,
)

ROOT = Path(__file__).resolve().parent.parent
BLOG_DIR = ROOT / "blog"
TEMPLATE_PATH = BLOG_DIR / "templates" / "index_template.html"
OUTPUT_PATH = BLOG_DIR / "index.html"


def main():
    print("Chargement des donnees...")
    data = load_all()
    results = results_full(data)

    print("Generation des chapitres...")
    chapters_html = "".join([
        chapter1.render(data),
        chapter2.render(data),
        chapter3.render(data, results),
        chapter4.render(data),
        chapter5.render(data),
        chapter6.render(data, results),
        chapter7.render(data),
        chapter8.render(data, results),
        chapter9.render(data, results),
    ])

    print("Assemblage du template...")
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    final_html = template.replace("{{ chapters }}", chapters_html)

    OUTPUT_PATH.write_text(final_html, encoding="utf-8")
    print(f"Site genere : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
