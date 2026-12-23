# Práctica 2: leer las alertas

**Objetivo:** entender los datos antes de escribir reglas sobre ellos.

**Necesitas:** la práctica anterior. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

```bash
cd ~/aiops-biblioteca
```

## Paso 1. Ver las primeras líneas

`head -4` muestra las 4 primeras líneas de un archivo:

```bash
head -4 data/alerts.csv
```

```text
timestamp,service,name,severity
2026-03-02T00:27:37+00:00,biblioteca-database,HighCpu,warning
2026-03-02T01:49:10+00:00,biblioteca-notifications,HighCpu,warning
2026-03-02T02:43:00+00:00,biblioteca-database,ConnectionsExhausted,critical
```

Es un **CSV**: texto con valores separados por comas. La primera línea nombra las columnas.

| Columna | Qué guarda |
|---|---|
| `timestamp` | Cuándo ocurrió. `T` separa fecha y hora; `+00:00` indica la hora universal, UTC |
| `service` | Qué servicio avisó |
| `name` | Qué problema vio |
| `severity` | `critical` (atender ya) o `warning` (revisar) |

**¿Por qué UTC?** Dos servidores en países distintos marcarían horas diferentes para el mismo instante. Con una hora común se pueden ordenar.

## Paso 2. Contar por gravedad

El símbolo `|` pasa la salida de un comando al siguiente:

```bash
tail -n +2 data/alerts.csv | cut -d, -f4 | sort | uniq -c
```

- `tail -n +2` omite la línea de títulos.
- `cut -d, -f4` se queda con la cuarta columna, separando por comas.
- `sort` junta los valores iguales y `uniq -c` los cuenta.

```text
    199 critical
    366 warning
```

Primera sorpresa: 199 alertas «críticas» en un día con 5 incidentes. La gravedad, por sí sola, no basta.

## Paso 3. Leer el archivo con Python

Abre la carpeta en tu editor y crea `read_alerts.py` con este contenido:

```python
"""Lee las alertas y muestra cuáles se repiten más."""

import csv
from collections import Counter
from pathlib import Path


def read_alerts(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


if __name__ == "__main__":
    alerts = read_alerts(Path("data/alerts.csv"))
    print(f"Alertas del día: {len(alerts)}")
    counts = Counter((alert["service"], alert["name"]) for alert in alerts)
    for (service, name), total in counts.most_common(5):
        print(f"{total:>4}  {service}  {name}")
```

Qué hay de nuevo:

- `with ... as file` abre el archivo y lo cierra solo, aunque haya un error.
- `csv.DictReader` convierte cada línea en un diccionario: `alert["service"]` en lugar de «la segunda columna».
- `Counter` cuenta cuántas veces aparece cada valor. Aquí, cada pareja de servicio y nombre.
- `-> list[dict]` documenta que la función devuelve una lista de diccionarios.
- `if __name__ == "__main__":` se cumple solo al ejecutar este archivo. **Impacto:** los siguientes programas podrán importar `read_alerts` sin que se imprima nada.

## Paso 4. Ejecutarlo

```bash
uv run read_alerts.py
```

```text
Alertas del día: 565
 103  biblioteca-gateway  HighErrorRate
  72  biblioteca-api  HighLatency
  46  biblioteca-notifications  QueueBacklog
  44  biblioteca-notifications  HighLatency
  41  biblioteca-database  DiskAlmostFull
```

Si aparece `FileNotFoundError`, no estás en `~/aiops-biblioteca` o falta generar los datos. Compruébalo con `pwd` y `ls data`.

## Paso 5. Sacar una conclusión equivocada

La alerta más repetida es `HighErrorRate` en `gateway`. ¿Es `gateway` el servicio con más problemas? Busca cuándo ocurre. `grep` muestra las líneas que contienen un texto:

```bash
grep "gateway,HighErrorRate" data/alerts.csv | cut -c12-13 | sort | uniq -c
```

`cut -c12-13` se queda con los caracteres 12 y 13 de cada línea, que son la hora:

```text
     14 02
     21 03
     33 07
      5 18
     30 19
```

Se concentra en tres momentos del día. Compáralos con las horas de `data/truth.csv`:

```bash
cat data/truth.csv
```

Coinciden con incidentes cuyo origen está en `database`, `api` o el propio `gateway`. **El servicio que más avisa no es necesariamente el que falla:** `gateway` está delante de todos y ve los errores de todos.

## Resultado

Sabes qué contiene cada columna y tienes `read_alerts`, que usarán los demás programas. Guárdalo:

```bash
git add read_alerts.py
git commit -m "feat: read alerts from csv"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 1: preparar el proyecto](01-preparar-el-proyecto.md) | [Práctica 3: deduplicar →](03-deduplicar.md) |
