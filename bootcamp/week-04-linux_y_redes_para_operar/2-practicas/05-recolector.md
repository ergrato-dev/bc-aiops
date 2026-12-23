# Práctica 5. Un recolector mínimo

**Objetivo:** escribir un programa que mida el equipo desde un contenedor sin privilegios y se detenga en orden.
**Necesitas:** la práctica 4 terminada.
**Tiempo:** 60 min.
**Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Separa leer de calcular

Leer `/proc` da un resultado distinto cada vez, y eso no se puede probar. Calcular sobre un texto siempre da lo mismo. Por eso son dos archivos. Crea `host.py` con los cálculos:

```python
"""Convierte los archivos de /proc en cifras. No lee archivos: recibe su texto."""


def memory_percent(meminfo):
    """Porcentaje de memoria que ya no está disponible."""
    values = {}
    for line in meminfo.splitlines():
        name, value = line.split(":")
        values[name] = int(value.split()[0])
    return round(100 * (1 - values["MemAvailable"] / values["MemTotal"]), 1)


def load_per_cpu(loadavg, cpus):
    """Carga media de un minuto repartida entre las CPU."""
    return round(float(loadavg.split()[0]) / cpus, 2)
```

**Cómo funciona `memory_percent`:** cada línea tiene la forma `MemTotal:  16377464 kB`. Se separa por `:`, se toma el primer número y se guarda en un diccionario.

**Para qué dividir la carga:** un 4 es mucho con 2 CPU y poco con 16. Repartida, 1.0 significa lo mismo en cualquier equipo: todas las CPU ocupadas.

## Paso 2. Prueba con datos fijos

Añade pytest como dependencia **de desarrollo**: sirve para programar, no para funcionar.

```bash
uv add --dev pytest==9.1.1
mkdir -p tests
```

Añade al final de `pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

- `pythonpath` permite que las pruebas importen `host`.
- `testpaths` evita que pytest entre en `service/`, que es otro proyecto con sus propias pruebas.

Crea `tests/test_host.py`:

```python
from host import load_per_cpu, memory_percent

MEMINFO = "MemTotal: 1000 kB\nMemFree: 100 kB\nMemAvailable: 400 kB\n"


def test_memory_uses_available_and_not_free():
    assert memory_percent(MEMINFO) == 60.0


def test_load_is_divided_by_the_number_of_cpus():
    assert load_per_cpu("4.00 1.00 0.50 2/300 999", cpus=8) == 0.5
```

```bash
uv run pytest -q
```

```text
..                                                                       [100%]
2 passed in 0.01s
```

Compruébalo al revés: en `host.py` cambia `MemAvailable` por `MemFree` y repite. Debe fallar con `assert 90.0 == 60.0`. Deshaz el cambio.

## Paso 3. El bucle

Crea `watch_host.py`:

```python
"""Muestra la memoria y la carga del equipo cada pocos segundos."""

import json
import os
import signal
import threading
from pathlib import Path

from host import load_per_cpu, memory_percent

INTERVAL = 5
stopping = threading.Event()
signal.signal(signal.SIGTERM, lambda signum, frame: stopping.set())

while not stopping.is_set():
    sample = {
        "memory_percent": memory_percent(Path("/proc/meminfo").read_text()),
        "load_per_cpu": load_per_cpu(Path("/proc/loadavg").read_text(), os.cpu_count()),
    }
    print(json.dumps(sample), flush=True)
    stopping.wait(INTERVAL)
print("cerrado en orden", flush=True)
```

**Lo nuevo:** `threading.Event` es un interruptor. `stopping.wait(5)` espera cinco segundos **o** hasta que alguien lo encienda. Con `time.sleep(5)`, la señal llegaría a mitad de la espera y el programa tardaría en irse.

## Paso 4. Que pytest no entre en la imagen

En `Dockerfile`, cambia la línea `RUN uv sync --locked` por:

```dockerfile
RUN uv sync --locked --no-dev
```

**¿Impacto?** Cada paquete de más en la imagen es código que alguien podría aprovechar y que tendrás que actualizar.

## Paso 5. Mide el equipo desde el contenedor

Usa la imagen de `centinela`, que ya tienes, con otra orden:

```bash
docker compose build centinela
docker compose run -d --name watch centinela /app/.venv/bin/python watch_host.py
sleep 7
time docker stop watch
docker logs watch
docker inspect -f "{{.State.ExitCode}}" watch
docker rm watch
```

```text
{"memory_percent": 55.0, "load_per_cpu": 0.4}
{"memory_percent": 55.5, "load_per_cpu": 0.4}
cerrado en orden
0
```

Se detuvo en unas dos décimas de segundo, con código `0`. Compara la memoria con la de tu equipo:

```bash
free -m
```

El dato es del **equipo**, no del contenedor, y no hizo falta ningún permiso especial. En Windows y macOS verás la máquina virtual en la que corre Docker.

## Paso 6. Lo que este recolector no puede hacer

| Prueba | Orden | Resultado esperado |
|---|---|---|
| ¿Ve procesos ajenos? | `docker compose run --rm centinela ls /proc` | Solo los suyos |
| ¿Controla Docker? | `docker compose run --rm centinela ls /var/run/docker.sock` | `No such file or directory` |
| ¿Modifica archivos? | `docker compose run --rm centinela touch /app/x` | `Read-only file system` |

Si alguien lo compromete, obtiene unas cifras de memoria. Esa es la medida de un buen recolector.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `No module named 'app'` | Falta `testpaths` en `pyproject.toml` |
| `No module named 'host'` | Falta `pythonpath` en `pyproject.toml` |
| `can't open file '/app/watch_host.py'` | No reconstruiste la imagen: `docker compose build centinela` |

## Resultado

Tienes un recolector probado, sin privilegios y que se cierra en orden. En el proyecto lo ampliarás con CPU, disco y presión, y guardará lo que mide.

```bash
git add host.py watch_host.py tests pyproject.toml uv.lock Dockerfile
git commit -m "Añade el recolector mínimo"
docker compose --profile lab down
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 4. DNS, TCP y HTTP](04-red.md) | [Proyecto. Cinco fallos ocultos y un recolector →](../3-proyecto/README.md) |
