"""Comprueba las convenciones del bootcamp que se pueden medir.

Uso: python3 scripts/verificar_contenido.py
Termina con código 1 si encuentra al menos un problema.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = {".md", ".py", ".sh", ".yml", ".yaml", ".json", ".toml", ".sql", ".svg"}
VOSEO = re.compile(
    r"\b(podés|tenés|querés|sabés|hacé|usá|configurá|ejecutá|revisá|fijate|mirá|probá|instalá|corré"
    r"|creá|agregá|dejá|empezá|verificá|comprobá|poné|vení|andá|decí|abrí|escribí|elegí tu|vos)\b",
    re.IGNORECASE,
)
MANAGERS = re.compile(r"(?<![\w-])(pip3? install|npm (install|ci|run|i|exec)|npx |uv pip )")
IMAGE = re.compile(r"^\s*(?:-\s*)?(?:image:|FROM)\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", re.MULTILINE | re.IGNORECASE)
LATEST = re.compile(r"[\w/.-]+(:|@)latest\b")
OPEN_PORT = re.compile(r"^\s*-\s*[\"']?(\d+(-\d+)?:\d|0\.0\.0\.0:)", re.MULTILINE)
REQUIRED = [
    "README.md", "rubrica-evaluacion.md", "checks.json", "1-teoria", "2-practicas", "3-proyecto/README.md",
    "4-recursos/ebooks-free/README.md", "4-recursos/videografia/README.md", "4-recursos/webgrafia/README.md",
    "5-glosario/README.md",
]
problems: list[str] = []


def report(kind: str, path: Path, detail: str = "") -> None:
    problems.append(f"{kind}: {path.relative_to(ROOT)} {detail}".rstrip())


def without_code(text: str) -> str:
    return re.sub(r"^( *)```.*?^\1```", "", text, flags=re.MULTILINE | re.DOTALL)


def slugify(heading: str) -> str:
    text = re.sub(r"[`*]", "", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def check_markdown(path: Path, text: str) -> None:
    prose = without_code(text)
    for target in re.findall(r"\]\(([^)\s]+)\)", prose) + re.findall(r'<img src="([^"]+)"', prose):
        if re.match(r"(https?|mailto):", target):
            continue
        name, _, anchor = target.partition("#")
        linked = (path.parent / name).resolve() if name else path
        if not linked.exists():
            report("ENLACE ROTO", path, target)
        elif anchor and linked.suffix == ".md":
            headings = re.findall(r"^#+ (.+)$", without_code(linked.read_text(encoding="utf-8")), re.MULTILINE)
            if anchor not in map(slugify, headings):
                report("ANCLA ROTA", path, target)


def check_svg(path: Path, text: str, markdown: str) -> None:
    for needed in ("viewBox=", 'role="img"', "<title", "<desc", "sans-serif"):
        if needed not in text:
            report("SVG INCOMPLETO", path, needed)
    if re.search(r"Gradient|<filter", text):
        report("SVG CON DEGRADADO O FILTRO", path)
    if path.name not in markdown:
        report("SVG SIN ENLAZAR", path)


def check_images(path: Path, text: str) -> None:
    stages: set[str] = set()
    for reference, stage in IMAGE.findall(text):
        if stage:
            stages.add(stage)
        if reference in stages or "$" in reference:
            continue
        if ":" not in reference.rsplit("/", 1)[-1] and "@sha256:" not in reference:
            report("IMAGEN SIN VERSIÓN", path, reference)
    if "compose" in path.name and OPEN_PORT.search(text):
        report("PUERTO FUERA DE 127.0.0.1", path)


def check_week(week: Path, published: set[str]) -> None:
    if not re.fullmatch(r"week-\d{2}-[a-z0-9_]+", week.name):
        report("NOMBRE DE SEMANA", week)
    if week.name not in published:
        report("SEMANA SIN MARCAR EN EL ÍNDICE", week)
    for name in REQUIRED:
        if not (week / name).exists():
            report("FALTA", week, name)
    readme = (week / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Tiempo")[-1].split("\n## ")[0]
    minutes = [int(h or 0) * 60 + int(m or 0) for h, m in re.findall(r"^\| (?!\*).*\| (?:(\d+) h)? ?(?:(\d+) min)? \|$", section, re.MULTILINE)]
    if sum(minutes) != 14 * 60:
        report("EL TIEMPO NO SUMA 14 H", week, f"{sum(minutes)} min")
    checks = json.loads((week / "checks.json").read_text(encoding="utf-8"))
    project = (week / "3-proyecto/README.md").read_text(encoding="utf-8")
    for check in checks["checks"]:
        if check["description"] not in project:
            report("COMPROBACIÓN SIN DOCUMENTAR", week, check["id"])
        hint = check["hint"].split(",")[0]
        if not (week / hint).exists():
            report("PISTA ROTA", week, hint)


def main() -> int:
    names = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    files = [ROOT / name for name in names if (ROOT / name).is_file()]
    contents = {path: path.read_text(encoding="utf-8") for path in files if path.suffix in TEXT or path.name == "Dockerfile"}
    markdown = "\n".join(text for path, text in contents.items() if path.suffix == ".md")
    own_rules = {ROOT / "scripts/verificar_contenido.py", ROOT / "CLAUDE.md"}

    for path in files:
        parts = path.relative_to(ROOT).parts
        if {"solution", "solucion", "solutions"} & set(parts):
            report("SOLUCIÓN PUBLICADA", path)
        if path.name in {"requirements.txt", "package-lock.json", "yarn.lock", "Pipfile"}:
            report("GESTOR PROHIBIDO", path)

    for path, text in contents.items():
        if path not in own_rules:
            for name, pattern in (("VOSEO", VOSEO), ("GESTOR PROHIBIDO", MANAGERS), ("SIN VERSIÓN", LATEST)):
                if found := pattern.search(text):
                    report(name, path, found.group(0))
        if path.suffix == ".md":
            check_markdown(path, text)
        elif path.suffix == ".svg":
            check_svg(path, text, markdown)
        elif path.name == "Dockerfile" or path.suffix in {".yml", ".yaml"}:
            check_images(path, text)
        elif path.suffix == ".sh" and "set -euo pipefail" not in text:
            report("SCRIPT SIN set -euo pipefail", path)

    index = (ROOT / "bootcamp/README.md").read_text(encoding="utf-8")
    published = set(re.findall(r"^\| \[\d{2}\]\(([\w-]+)/README\.md\) \| \[[^\]]+\]\(\1/README\.md\) \| ✅ \|$", index, re.MULTILINE))
    for week in sorted((ROOT / "bootcamp").glob("week-*")):
        check_week(week, published)

    print("\n".join(problems) or f"OK: {len(files)} archivos sin problemas.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
