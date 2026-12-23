# Práctica 5: medir

**Objetivo:** comparar los incidentes propuestos con los reales y elegir la ventana con datos.

**Necesitas:** `group.py` y haber leído [Medir el valor](../1-teoria/04-medir-el-valor.md). **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Decidir qué cuenta como acierto

Un incidente real está encontrado si algún grupo contiene **su alerta de origen** y esta empezó como mucho a 10 minutos de la hora real. Cada grupo cuenta una sola vez: así, un grupo gigante que lo mezcla todo no puede acertar cinco veces.

## Paso 2. Escribir el medidor

Crea `measure.py`:

```python
"""Compara los incidentes propuestos con los reales."""

from datetime import datetime, timedelta
from pathlib import Path

from deduplicate import deduplicate
from group import group, is_incident
from read_alerts import read_alerts

TOLERANCE = timedelta(minutes=10)


def measure(alerts: list[dict], truth: list[dict], window: timedelta) -> dict:
    groups = [members for members in group(deduplicate(alerts), window) if is_incident(members)]
    matched: set[int] = set()
    delays: list[float] = []

    for incident in truth:
        started = datetime.fromisoformat(incident["started_at"])
        root = (incident["root_service"], incident["root_alert"])
        for index, members in enumerate(groups):
            found = [m for m in members if (m["service"], m["name"]) == root]
            if index not in matched and found and abs(found[0]["first_seen"] - started) <= TOLERANCE:
                matched.add(index)
                delays.append((found[0]["first_seen"] - started).total_seconds())
                break

    return {
        "incidents": len(groups),
        "found": len(matched),
        "false": len(groups) - len(matched),
        "noise_reduction": 1 - len(groups) / len(alerts),
        "delay_seconds": sum(delays) / len(delays) if delays else None,
    }


if __name__ == "__main__":
    alerts = read_alerts(Path("data/alerts.csv"))
    truth = read_alerts(Path("data/truth.csv"))
    print("ventana  propuestos  encontrados  falsos  ruido quitado")
    for minutes in (0, 10, 60, 300, 1440):
        result = measure(alerts, truth, timedelta(minutes=minutes))
        print(
            f"{minutes:>4} min  {result['incidents']:>10}  {result['found']:>8}/{len(truth)}"
            f"  {result['false']:>6}  {result['noise_reduction']:>12.1%}"
        )
```

Lo nuevo:

- `set` es una colección sin repetidos. `matched` guarda los números de los grupos ya usados.
- `enumerate(groups)` da a la vez la posición y el elemento.
- `break` deja de buscar en cuanto encuentra el grupo.
- `:.1%` muestra 0,9858 como `98.6%`.
- `sum(delays) / len(delays) if delays else None` evita dividir por cero cuando no se encontró nada.

Fíjate en que `read_alerts` también sirve para leer `truth.csv`: las dos tablas son CSV.

## Paso 3. Ejecutarlo

```bash
uv run measure.py
```

```text
ventana  propuestos  encontrados  falsos  ruido quitado
   0 min           8         5/5       3         98.6%
  10 min           8         5/5       3         98.6%
  60 min           8         5/5       3         98.6%
 300 min           4         4/5       0         99.3%
1440 min           1         1/5       0         99.8%
```

## Paso 4. Interpretarlo

- **La última fila es la que más ruido quita y la peor de todas.** Junta el día entero en un incidente y pierde 4 de 5. Por eso el ruido quitado nunca se lee solo.
- **Entre 0 y 60 minutos el resultado es idéntico.** En este día los incidentes están muy separados, así que la ventana casi no importa. No significa que dé igual siempre: significa que **estos datos no permiten elegir** entre 10 y 60.
- **Los 3 falsos** no se arreglan cambiando la ventana. Hace falta otra información, y la tienes: el número de repeticiones. Lo usarás en el proyecto.

Con ventana de 10 minutos, la precisión es 5 / 8 = 62,5 % y la cobertura, 100 %.

## Paso 5. Dudar del resultado

Un 100 % de cobertura debería hacerte desconfiar. Aquí tiene explicación: los datos los fabrica un programa, son limpios y cada incidente tiene una alerta crítica clara. En un sistema real hay avisos que se pierden, relojes desajustados y fallos sin ninguna alerta. Desde la semana 09 trabajarás con fallos que provocas tú en un servicio de verdad.

## Resultado

Tienes una **línea base medida**: ventana de 10 minutos, 5 de 5 encontrados y 3 falsos. Todo lo que construyas después tiene que mejorarla.

```bash
git add measure.py
git commit -m "feat: measure grouping against real incidents"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 4: agrupar en incidentes](04-agrupar-en-incidentes.md) | [Proyecto de la semana 01: primer resumen de incidentes →](../3-proyecto/README.md) |
