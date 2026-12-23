"""Guarda los incidentes en PostgreSQL. Ejecutarlo de nuevo actualiza, no duplica."""

import os
from pathlib import Path

import psycopg

from centinela import detect

# TODO 2: si el incidente ya existe, actualiza ended_at, alert_count y services.
UPSERT = """
INSERT INTO incidents (root_service, root_name, started_at, ended_at, alert_count, services)
VALUES (%(root_service)s, %(root_name)s, %(started_at)s, %(ended_at)s, %(alert_count)s, %(services)s)
"""


def to_row(incident: dict) -> dict:
    root = incident["root_candidate"]
    return {**incident, "root_service": root["service"], "root_name": root["name"]}


def main() -> None:
    rows = [to_row(incident) for incident in detect()]
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        connection.execute(Path("schema.sql").read_text(encoding="utf-8"))
        with connection.cursor() as cursor:
            cursor.executemany(UPSERT, rows)
        total = connection.execute("SELECT count(*) FROM incidents").fetchone()[0]
    print(f"{len(rows)} incidentes procesados, {total} en la base de datos")


if __name__ == "__main__":
    main()
