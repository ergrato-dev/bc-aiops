"""Genera la tabla Anterior | Siguiente al pie de cada documento.

Uso: python3 scripts/navegacion.py [--check]
Con --check no escribe: termina con código 1 si algún pie está desactualizado.
"""

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- navegacion -->"
DOCS = [
    "docs/README.md",
    "docs/setup-entorno.md",
    "docs/proyecto-hilo-conductor.md",
    "docs/perfiles-de-laboratorio.md",
    "docs/autograding.md",
    "docs/stack-versions.md",
    "docs/temario.md",
    "bootcamp/README.md",
]


def week_pages(week: Path) -> list[Path]:
    """Devuelve los documentos de una semana en orden de lectura."""
    pages = [week / "README.md"]
    pages += sorted((week / "1-teoria").glob("*.md"))
    practices = week / "2-practicas"
    pages += sorted([*practices.glob("*.md"), *practices.glob("*/README.md")])
    pages.append(week / "3-proyecto/README.md")
    pages += [week / f"4-recursos/{name}/README.md" for name in ("ebooks-free", "videografia", "webgrafia")]
    pages += [week / "5-glosario/README.md", week / "rubrica-evaluacion.md"]
    return [page for page in pages if page.exists()]


def title(page: Path) -> str:
    match = re.search(r"^# (.+)$", page.read_text(encoding="utf-8"), re.MULTILINE)
    if not match:
        sys.exit(f"SIN TÍTULO: {page.relative_to(ROOT)}")
    return match.group(1).replace("|", "\\|")


def cell(page: Path | None, origin: Path, arrow: str) -> str:
    if page is None:
        return "—"
    target = os.path.relpath(page, origin.parent)
    text = f"← {title(page)}" if arrow == "left" else f"{title(page)} →"
    return f"[{text}]({target})"


def main() -> int:
    check = "--check" in sys.argv
    pages = [ROOT / name for name in DOCS]
    for week in sorted((ROOT / "bootcamp").glob("week-*")):
        pages += week_pages(week)

    stale = []
    for index, page in enumerate(pages):
        previous = pages[index - 1] if index else None
        following = pages[index + 1] if index + 1 < len(pages) else None
        old = page.read_text(encoding="utf-8")
        body = old.split(MARK)[0].rstrip()
        footer = (
            f"{MARK}\n\n---\n\n| Anterior | Siguiente |\n|:---|---:|\n"
            f"| {cell(previous, page, 'left')} | {cell(following, page, 'right')} |\n"
        )
        new = f"{body}\n\n{footer}"
        if new != old:
            stale.append(page.relative_to(ROOT))
            if not check:
                page.write_text(new, encoding="utf-8")

    for page in stale:
        print(f"{'DESACTUALIZADO' if check else 'actualizado'}: {page}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
