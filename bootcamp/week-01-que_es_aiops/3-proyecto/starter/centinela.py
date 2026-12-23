"""centinela, semana 01: convierte alertas en incidentes.

Lee data/alerts.csv y escribe incidents.json. No puede leer data/truth.csv:
en producción nadie te da las respuestas.
"""

import json
from pathlib import Path

from deduplicate import deduplicate
from group import group
from read_alerts import read_alerts

MIN_REPEATS = 1  # TODO 1: elige el mínimo de repeticiones que descarta las falsas alarmas.


def is_incident(members: list[dict]) -> bool:
    # TODO 1: exige que la alerta crítica se haya repetido al menos MIN_REPEATS veces.
    return any(member["severity"] == "critical" for member in members)


def describe(number: int, members: list[dict]) -> dict:
    # TODO 2: el origen probable es la primera alerta crítica que cumple la regla,
    # no el primer miembro del grupo.
    root = members[0]
    # TODO 3: añade ended_at, alert_count y services (lista ordenada, sin repetidos).
    return {
        "id": f"C-{number:03d}",
        "started_at": root["first_seen"].isoformat(),
        "root_candidate": {"service": root["service"], "name": root["name"]},
    }


def main() -> None:
    episodes = deduplicate(read_alerts(Path("data/alerts.csv")))
    incidents = [members for members in group(episodes) if is_incident(members)]
    report = [describe(number, members) for number, members in enumerate(incidents, start=1)]
    Path("incidents.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(report)} incidentes en incidents.json")


if __name__ == "__main__":
    main()
