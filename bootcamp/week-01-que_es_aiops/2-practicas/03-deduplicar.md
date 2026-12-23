# Práctica 3: deduplicar

**Objetivo:** convertir las repeticiones de una alerta en un solo episodio.

**Necesitas:** `read_alerts.py` de la práctica anterior. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

![Las alertas repetidas se unen en episodios y los episodios cercanos en un incidente](../0-assets/04-alertas-episodios-incidente.svg)

Hoy haces la primera flecha del dibujo; en la siguiente práctica, la segunda.

## Paso 1. Pensar la regla

Dos alertas son **la misma** si coinciden su servicio y su nombre. Esa pareja se llama **huella** (*fingerprint*).

¿Y si el disco se llena hoy a las 11:00 y otra vez a las 20:00? Es la misma huella, pero son dos episodios. Hace falta un límite: si pasan más de **5 minutos** sin repetirse, el episodio terminó.

¿Por qué 5? En estos datos las repeticiones llegan cada 50-80 segundos. Cinco minutos tolera que se pierdan tres seguidas sin partir el episodio en dos.

## Paso 2. Escribir el programa

Crea `deduplicate.py`:

```python
"""Une las repeticiones de una misma alerta en un solo episodio."""

from datetime import datetime, timedelta
from pathlib import Path

from read_alerts import read_alerts

QUIET = timedelta(minutes=5)


def deduplicate(alerts: list[dict], quiet: timedelta = QUIET) -> list[dict]:
    episodes: list[dict] = []
    # Último episodio abierto de cada huella. Sin él habría que recorrer
    # todos los episodios por cada alerta.
    latest: dict[tuple[str, str], dict] = {}

    for alert in sorted(alerts, key=lambda item: item["timestamp"]):
        moment = datetime.fromisoformat(alert["timestamp"])
        fingerprint = (alert["service"], alert["name"])
        episode = latest.get(fingerprint)

        if episode and moment - episode["last_seen"] <= quiet:
            episode["last_seen"] = moment
            episode["count"] += 1
        else:
            episode = {
                "service": alert["service"],
                "name": alert["name"],
                "severity": alert["severity"],
                "first_seen": moment,
                "last_seen": moment,
                "count": 1,
            }
            episodes.append(episode)
            latest[fingerprint] = episode

    return episodes


if __name__ == "__main__":
    alerts = read_alerts(Path("data/alerts.csv"))
    episodes = deduplicate(alerts)
    print(f"{len(alerts)} alertas -> {len(episodes)} episodios")
    for episode in sorted(episodes, key=lambda item: item["count"], reverse=True)[:5]:
        print(f"{episode['first_seen']:%H:%M}  {episode['count']:>3} veces  {episode['service']}  {episode['name']}")
```

Cómo funciona:

- `datetime.fromisoformat` convierte el texto `2026-03-02T02:43:00+00:00` en una fecha con la que se puede operar. Restar dos fechas da un `timedelta`, una duración.
- `latest` recuerda el último episodio de cada huella. Una **tupla** `(servicio, nombre)` puede ser clave de un diccionario; una lista no.
- `latest.get(fingerprint)` devuelve `None` si la huella no ha aparecido. `latest[fingerprint]` daría un error.
- `episode` es el mismo objeto en `episodes` y en `latest`: al sumar 1 en un sitio cambia en los dos.
- `:%H:%M` dentro de la cadena muestra solo hora y minutos, y `:>3` alinea a la derecha en 3 espacios.

## Paso 3. Ejecutarlo

```bash
uv run deduplicate.py
```

```text
565 alertas -> 54 episodios
14:37   46 veces  biblioteca-notifications  QueueBacklog
14:39   44 veces  biblioteca-notifications  HighLatency
11:05   41 veces  biblioteca-database  DiskAlmostFull
11:06   39 veces  biblioteca-database  SlowQueries
18:51   38 veces  biblioteca-api  HighMemory
```

De 565 mensajes a 54, sin perder información: cada episodio conserva cuándo empezó, cuándo terminó y cuántas veces se repitió.

Si obtienes 565 episodios, estás creando uno por alerta: revisa que guardas el episodio en `latest[fingerprint]`.

## Paso 4. Cambiar el límite

Pruébalo con medio minuto, sin tocar el archivo. `python -c` ejecuta el código que va entre comillas:

```bash
uv run python -c '
from datetime import timedelta
from pathlib import Path
from deduplicate import deduplicate
from read_alerts import read_alerts

alerts = read_alerts(Path("data/alerts.csv"))
for minutes in (0.5, 5, 600):
    print(minutes, len(deduplicate(alerts, timedelta(minutes=minutes))))
'
```

```text
0.5 564
5 54
600 18
```

- Con **medio minuto** casi no se une nada, porque las repeticiones tardan más en llegar.
- Con **600 minutos** se unen problemas separados por horas, y parecen uno solo.

El umbral no es un detalle técnico: decide qué entiende tu programa por «el mismo problema».

## Resultado

Tienes `deduplicate`, que reduce 565 alertas a 54 episodios. Guárdalo:

```bash
git add deduplicate.py
git commit -m "feat: deduplicate alerts into episodes"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 2: leer las alertas](02-leer-las-alertas.md) | [Práctica 4: agrupar en incidentes →](04-agrupar-en-incidentes.md) |
