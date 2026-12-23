# Práctica 3. Memoria y disco

**Objetivo:** provocar una muerte por memoria y un disco lleno, y demostrar cada causa.
**Necesitas:** la práctica 2 terminada y `toolbox` encendido.
**Tiempo:** 75 min.
**Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Una fuga de memoria

Una **fuga** es memoria que un programa pide y nunca devuelve. Crea `lab/leak.py`:

```python
"""Fuga de memoria: guarda 10 MiB por vuelta y nunca los suelta."""

import time

blocks = []
while True:
    blocks.append(b"x" * 10 * 1024 * 1024)
    print(f"{len(blocks) * 10} MiB")
    time.sleep(0.3)
```

Ejecútalo. El límite del contenedor es de 256 MiB:

```bash
docker compose run --name leaker toolbox python3 leak.py
docker inspect -f "codigo={{.State.ExitCode}} oom={{.State.OOMKilled}}" leaker
docker rm leaker
```

Final de la salida:

```text
230 MiB
240 MiB
250 MiB
codigo=137 oom=true
```

No hay mensaje de error ni traza de Python: el proceso desapareció. `SIGKILL` no se puede atender, así que el programa no pudo despedirse. **Un log que se corta sin explicación** es la huella típica.

El código `137` no basta, porque `docker stop` también lo produce. `OOMKilled` es lo que confirma la memoria.

## Paso 2. Cuando muere un hijo y no el contenedor

Un contenedor puede tener varios procesos. Repite la fuga **dentro** de `toolbox`, donde el proceso 1 es otro:

```bash
docker compose exec toolbox python3 leak.py
docker compose exec toolbox cat /sys/fs/cgroup/memory.events
docker compose ps toolbox --format "{{.Status}}"
```

```text
240 MiB
250 MiB
low 0
high 0
max 37
oom 1
oom_kill 1
oom_group_kill 0
Up 11 seconds
```

El contenedor sigue encendido y Docker no avisa de nada, pero `oom_kill` vale 1. Es el caso peligroso: un servicio con varios procesos pierde uno, el padre crea otro y solo ves peticiones que fallan de vez en cuando.

| Contador | Significado |
|---|---|
| `max` | Veces que chocó con el límite y el kernel tuvo que recuperar memoria |
| `oom_kill` | Procesos que el kernel mató |

## Paso 3. Un disco lleno sin archivos

Crea `lab/fill.py`:

```python
"""Llena /work con un archivo borrado que sigue abierto."""

import os
import time

path = "/work/report.tmp"
with open(path, "wb", buffering=0) as output:
    os.remove(path)
    written = 0
    try:
        while True:
            written += output.write(b"x" * 1024 * 1024)
    except OSError as error:
        print(f"{written // 1024 // 1024} MiB escritos: {error}")
    time.sleep(300)
```

**Cómo funciona:** abre un archivo, lo borra de inmediato y sigue escribiendo en él. Linux lo permite: el nombre desaparece, pero los datos siguen mientras alguien lo tenga abierto.

```bash
docker compose exec -d toolbox python3 fill.py
sleep 2
docker compose exec toolbox df -h /work
docker compose exec toolbox du -sh /work
docker compose exec toolbox cp /etc/passwd /work/
```

```text
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            32M   32M     0 100% /work
0	/work
cp: error writing '/work/passwd': No space left on device
```

`df` dice que no queda sitio y `du`, que la carpeta ocupa cero. Los dos dicen la verdad: `df` cuenta bloques y `du`, archivos con nombre.

## Paso 4. Encuentra al culpable

Busca, entre los archivos abiertos de cada proceso, los borrados:

```bash
docker compose exec toolbox sh -c "ls -l /proc/[0-9]*/fd 2>/dev/null | grep deleted"
```

```text
l-wx------ 1 lab lab 64 Dec 23 06:24 3 -> /work/report.tmp (deleted)
```

- `/proc/[0-9]*/fd` son las carpetas de archivos abiertos de todos los procesos.
- `2>/dev/null` oculta los avisos de las carpetas que no puedes leer.

Termina el proceso y mira el espacio:

```bash
docker compose exec toolbox pkill -f fill.py
docker compose exec toolbox df -h /work
```

```text
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            32M     0   32M   0% /work
```

Vuelven los 32 MB sin borrar ningún archivo.

## Paso 5. El disco que se llena solo

Los logs son la causa más habitual. Comprueba que los tuyos tienen límite:

```bash
docker inspect -f "{{.Name}} {{json .HostConfig.LogConfig}}" $(docker compose ps -q)
```

Cada línea debe contener `"max-file":"3","max-size":"10m"`:

```text
/aiops-biblioteca-service-1 {"Type":"json-file","Config":{"max-file":"3","max-size":"10m"}}
/aiops-biblioteca-postgres-1 {"Type":"json-file","Config":{"max-file":"3","max-size":"10m"}}
```

Como mucho, 30 MB por contenedor. **¿Impacto?** Hay un precio: con muchos errores, los logs antiguos se pierden antes. En la semana 06 los enviarás a un sistema que los conserva.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `df` no marca 100 % | Espera un par de segundos y repite |
| `grep` no encuentra `deleted` | `fill.py` ya terminó: dura cinco minutos. Repite el paso 3 |
| Algún contenedor muestra `"Config":{}` | Se creó antes de añadir los límites. Ejecuta `docker compose --profile lab up -d` |

## Resultado

Sabes demostrar una muerte por memoria aunque el contenedor siga vivo, y recuperar un disco lleno por un archivo invisible.

```bash
git add lab
git commit -m "Añade las pruebas de memoria y disco"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 2. CPU: uso, espera y freno](02-cpu.md) | [Práctica 4. DNS, TCP y HTTP →](04-red.md) |
