"""Puntúa incidents.json contra data/truth.csv. No lo modifiques."""

import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

TOLERANCE = timedelta(minutes=10)


def main() -> int:
    incidents = json.loads(Path("incidents.json").read_text(encoding="utf-8"))
    with Path("data/truth.csv").open(encoding="utf-8", newline="") as file:
        truth = list(csv.DictReader(file))
    with Path("data/alerts.csv").open(encoding="utf-8", newline="") as file:
        total_alerts = len(list(csv.DictReader(file)))

    pending = list(incidents)
    found = correct_root = 0
    for real in truth:
        started = datetime.fromisoformat(real["started_at"])
        near = [i for i in pending if abs(datetime.fromisoformat(i["started_at"]) - started) <= TOLERANCE]
        if not near:
            continue
        found += 1
        pending.remove(near[0])
        root = near[0]["root_candidate"]
        correct_root += (root["service"], root["name"]) == (real["root_service"], real["root_alert"])

    print(f"encontrados={found}/{len(truth)}")
    print(f"falsos={len(pending)}")
    print(f"origen_correcto={correct_root}/{len(truth)}")
    print(f"ruido_quitado={1 - len(incidents) / total_alerts:.1%}")
    return 0 if found == correct_root == len(truth) and not pending else 1


if __name__ == "__main__":
    sys.exit(main())
