# Práctica 4: agrupar en incidentes

**Objetivo:** juntar los episodios que probablemente pertenecen al mismo problema.

**Necesitas:** `deduplicate.py`. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Pensar la regla

Cuando `database` falla, `api` avisa uno o dos minutos después y `gateway` un poco más tarde. Una regla simple: **los episodios que empiezan en los 10 minutos siguientes al primero son del mismo grupo**.

Un grupo se considera incidente si contiene al menos una alerta `critical`. Los demás son avisos sueltos.

Es una suposición, no una verdad: dos problemas sin relación pueden empezar a la vez.

## Paso 2. Escribir el programa

Crea `group.py`:

```python
"""Agrupa episodios cercanos en el tiempo en un mismo incidente."""

from datetime import timedelta
from pathlib import Path

from deduplicate import deduplicate
from read_alerts import read_alerts

WINDOW = timedelta(minutes=10)


def group(episodes: list[dict], window: timedelta = WINDOW) -> list[list[dict]]:
    groups: list[list[dict]] = []
    for episode in sorted(episodes, key=lambda item: item["first_seen"]):
        if groups and episode["first_seen"] - groups[-1][0]["first_seen"] <= window:
            groups[-1].append(episode)
        else:
            groups.append([episode])
    return groups


def is_incident(members: list[dict]) -> bool:
    return any(member["severity"] == "critical" for member in members)


if __name__ == "__main__":
    episodes = deduplicate(read_alerts(Path("data/alerts.csv")))
    groups = group(episodes)
    incidents = [members for members in groups if is_incident(members)]
    print(f"{len(episodes)} episodios -> {len(groups)} grupos -> {len(incidents)} incidentes")
    for members in incidents:
        names = ", ".join(f"{member['service']}/{member['name']}" for member in members)
        print(f"{members[0]['first_seen']:%H:%M}  {names}")
```

Lo nuevo:

- `groups[-1]` es el último grupo y `groups[-1][0]`, el primer episodio de ese grupo. La ventana se mide siempre desde ahí.
- `if groups and ...`: una lista vacía equivale a falso. Sin esa comprobación, el primer episodio fallaría con `IndexError`.
- `any(...)` devuelve verdadero si al menos un elemento cumple la condición.

## Paso 3. Ejecutarlo

```bash
uv run group.py
```

```text
54 episodios -> 34 grupos -> 8 incidentes
02:43  biblioteca-database/ConnectionsExhausted, biblioteca-api/HighLatency, biblioteca-gateway/HighErrorRate, biblioteca-api/HighErrorRate
05:05  biblioteca-database/HighCpu, biblioteca-api/HealthCheckFailed
07:11  biblioteca-gateway/CertificateExpired, biblioteca-notifications/HighCpu, biblioteca-gateway/HighErrorRate
11:05  biblioteca-database/DiskAlmostFull, biblioteca-database/SlowQueries, biblioteca-api/HighLatency
13:18  biblioteca-gateway/HealthCheckFailed
14:37  biblioteca-notifications/QueueBacklog, biblioteca-notifications/HighLatency, biblioteca-api/HighCpu
17:37  biblioteca-api/HealthCheckFailed
18:42  biblioteca-api/HighCpu, biblioteca-api/HighCpu, biblioteca-api/HighMemory
```

## Paso 4. Leer el resultado con ojo crítico

De 565 avisos a 8 líneas. Pero mira tres de ellas:

**Las 05:05, 13:18 y 17:37.** Solo contienen un `HealthCheckFailed`. ¿Fue un problema real o un tropiezo de un instante? Cuenta cuántas veces se repitió:

```bash
grep HealthCheckFailed data/alerts.csv
```

```text
2026-03-02T05:06:00+00:00,biblioteca-api,HealthCheckFailed,critical
2026-03-02T13:18:00+00:00,biblioteca-gateway,HealthCheckFailed,critical
2026-03-02T17:37:00+00:00,biblioteca-api,HealthCheckFailed,critical
```

Una vez cada uno. Se recuperaron solos: son falsas alarmas.

**Las 18:42.** El problema real es `HighMemory`, que empezó a las 18:51. Un pico de CPU sin relación abrió el grupo nueve minutos antes. Dos consecuencias:

1. El primer episodio del grupo **no** es el origen del problema.
2. La ventana se cerró a las 18:52 y dejó fuera los reinicios de `api` y los errores de `gateway`, que llegaron después.

Compruébalo:

```bash
grep -E "Restarted|T18:5.*HighErrorRate" data/alerts.csv | head -3
```

```text
2026-03-02T18:54:00+00:00,biblioteca-api,Restarted,warning
2026-03-02T18:55:00+00:00,biblioteca-gateway,HighErrorRate,warning
2026-03-02T18:55:10+00:00,biblioteca-api,Restarted,warning
```

No corrijas esto todavía. Agrupar solo por tiempo tiene este límite, y en las semanas 20 y 21 añadirás la información que falta: qué servicio depende de cuál.

## Resultado

Tienes un agrupador sencillo, sabes que propone 8 incidentes y sospechas que 3 son falsos. En la siguiente práctica lo demuestras con números.

```bash
git add group.py
git commit -m "feat: group episodes into incidents"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 3: deduplicar](03-deduplicar.md) | [Práctica 5: medir →](05-medir.md) |
