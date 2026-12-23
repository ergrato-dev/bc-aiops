"""Genera un día de alertas de un servicio ficticio y la lista de incidentes reales.

Qué hace: escribe data/alerts.csv (lo que ve la guardia) y data/truth.csv (lo que
pasó de verdad). Para qué: medir un agrupador de alertas contra una referencia.
Impacto: el slug fija el azar, así que cada dominio tiene su propio día, siempre
el mismo. No modifiques este archivo: tus resultados dejarían de ser comparables.

Uso: uv run generate_alerts.py <slug>
"""

import csv
import random
import re
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

DAY = datetime(2026, 3, 2, tzinfo=UTC)

# Cada escenario: servicio origen, alerta origen y alertas que arrastra.
SCENARIOS = [
    ("database", "ConnectionsExhausted", [("api", "HighErrorRate"), ("api", "HighLatency"), ("gateway", "HighErrorRate")]),
    ("database", "DiskAlmostFull", [("database", "SlowQueries"), ("api", "HighLatency")]),
    ("notifications", "QueueBacklog", [("notifications", "HighLatency")]),
    ("api", "HighMemory", [("api", "Restarted"), ("gateway", "HighErrorRate")]),
    ("gateway", "CertificateExpired", [("gateway", "HighErrorRate")]),
]
FLAPPING = [("api", "HighCpu"), ("notifications", "HighCpu"), ("database", "HighCpu")]


def build(slug: str) -> tuple[list[dict], list[dict]]:
    rng = random.Random(slug)
    alerts: list[dict] = []
    truth: list[dict] = []

    def add(moment: datetime, service: str, name: str, severity: str) -> None:
        alerts.append(
            {
                "timestamp": moment.replace(microsecond=0).isoformat(),
                "service": f"{slug}-{service}",
                "name": name,
                "severity": severity,
            }
        )

    # Un incidente por franja de 4 h, con separación suficiente para distinguirlos.
    for index, (service, name, effects) in enumerate(rng.sample(SCENARIOS, k=len(SCENARIOS))):
        start = DAY + timedelta(hours=2 + index * 4, minutes=rng.randint(0, 90))
        length = timedelta(minutes=rng.randint(25, 55))
        truth.append(
            {
                "incident_id": f"INC-{index + 1:03d}",
                "started_at": start.isoformat(),
                "ended_at": (start + length).isoformat(),
                "root_service": f"{slug}-{service}",
                "root_alert": name,
            }
        )
        signals = [(service, name, "critical", 0)]
        signals += [(s, n, "warning", rng.randint(1, 4)) for s, n in effects]
        for signal_service, signal_name, severity, delay in signals:
            moment = start + timedelta(minutes=delay)
            while moment < start + length:
                add(moment, signal_service, signal_name, severity)
                moment += timedelta(seconds=rng.randint(50, 80))

    # Ruido: alertas sueltas de CPU que se resuelven solas.
    for _ in range(40):
        service, name = rng.choice(FLAPPING)
        add(DAY + timedelta(seconds=rng.randint(0, 86_399)), service, name, "warning")

    # Falsas alarmas graves: un health check que falla una vez y se recupera.
    for hour in rng.sample([0, 5, 9, 13, 17, 23], k=3):
        moment = DAY + timedelta(hours=hour, minutes=rng.randint(0, 50))
        add(moment, rng.choice(["api", "gateway"]), "HealthCheckFailed", "critical")

    alerts.sort(key=lambda alert: (alert["timestamp"], alert["service"], alert["name"]))
    return alerts, truth


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z][a-z0-9-]*", sys.argv[1]):
        sys.exit("Uso: uv run generate_alerts.py <slug>, en minúsculas y sin tildes")
    alerts, truth = build(sys.argv[1])
    write_csv(Path("data/alerts.csv"), alerts)
    write_csv(Path("data/truth.csv"), truth)
    print(f"{len(alerts)} alertas y {len(truth)} incidentes reales en data/")


if __name__ == "__main__":
    main()
