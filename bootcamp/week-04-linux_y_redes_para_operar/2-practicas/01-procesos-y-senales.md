# Práctica 1. Procesos y señales

**Objetivo:** ver los procesos de un contenedor, detenerlo en orden y comprobar qué queda a la vista de otros usuarios.
**Necesitas:** el proyecto `aiops-biblioteca` como quedó en la semana 03.
**Tiempo:** 75 min.
**Carpeta:** `~/aiops-biblioteca`. Todos los comandos se ejecutan ahí.

## Paso 1. Pon límites a todos los contenedores

Abre `compose.yaml`. El bloque `x-hardened` queda así:

```yaml
x-hardened: &hardened
  read_only: true
  cap_drop: [ALL]
  security_opt: ["no-new-privileges:true"]
  mem_limit: 256m
  cpus: 1
  pids_limit: 128
  logging: &logging
    driver: json-file
    options:
      max-size: 10m
      max-file: "3"
```

**Lo nuevo:**

- `cpus: 1`: como máximo, el tiempo de una CPU.
- `pids_limit: 128`: como máximo, 128 procesos e hilos.
- `logging`: cada archivo de log crece hasta 10 MB y se conservan tres. Sin esto, Docker los deja crecer hasta llenar el disco.
- `&logging` pone nombre al bloque para reutilizarlo.

PostgreSQL no usa `x-hardened`. Añade estas líneas al servicio `postgres`, debajo de `mem_limit: 512m` y con la misma sangría:

```yaml
    cpus: 2
    pids_limit: 256
    logging: *logging
```

## Paso 2. Crea la caja de herramientas

La imagen del servicio no lleva herramientas de diagnóstico, y así debe seguir: lo que ayuda a investigar también ayuda a quien ataca. Irán en un contenedor aparte que solo enciendes cuando lo necesitas.

Crea las carpetas:

```bash
mkdir -p toolbox lab
```

Crea `toolbox/Dockerfile`:

```dockerfile
FROM ubuntu:noble-20261120.1

RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
        ca-certificates procps iproute2 bind9-dnsutils curl python3 \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --uid 10002 --no-create-home lab
USER lab
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /lab
CMD ["sleep", "infinity"]
```

| Paquete | Qué aporta |
|---|---|
| `procps` | `ps`, `top`, `pkill` |
| `iproute2` | `ss`, `ip` |
| `bind9-dnsutils` | `dig`, para consultar DNS |
| `ca-certificates` | Certificados con los que `curl` comprueba HTTPS |

El usuario es el `10002`, distinto del `10001` que usa el servicio. En el paso 5 verás por qué importa.

Añade este servicio a `compose.yaml`, encima de la línea `networks:` que empieza sin sangría:

```yaml
  # Herramientas de diagnóstico. No forma parte del servicio: se enciende solo cuando hace falta.
  toolbox:
    <<: *hardened
    profiles: [lab]
    build: ./toolbox
    memswap_limit: 256m
    tmpfs: ["/work:size=32m,uid=10002"]
    volumes:
      - ./lab:/lab:ro
    networks: [backend]
```

- `memswap_limit` igual a `mem_limit`: el contenedor no puede usar swap. Así el límite de memoria es exacto.
- `tmpfs`: una carpeta en memoria de 32 MB. Será el disco que llenes en la práctica 3.

Enciende todo:

```bash
docker compose --profile lab up -d --build --wait
docker compose ps --format "{{.Service}} {{.Status}}"
```

Salida esperada, con otros tiempos:

```text
postgres Up About a minute (healthy)
service Up About a minute (healthy)
toolbox Up 2 seconds
```

## Paso 3. Mira los procesos

```bash
docker compose exec toolbox ps -eo pid,ppid,user,stat,rss,args
```

`-e` pide todos los procesos y `-o` elige las columnas. `rss` es la memoria física que usa, en KiB.

```text
    PID    PPID USER     STAT   RSS COMMAND
      1       0 lab      Ss    1532 sleep infinity
      7       0 lab      Rs    4128 ps -eo pid,ppid,user,stat,rss,args
```

Solo hay dos: el que mantiene vivo el contenedor y el propio `ps`. El contenedor tiene su **namespace** de procesos y no ve los demás.

Pregunta ahora por los permisos del proceso 1:

```bash
docker compose exec toolbox grep -E "^(State|Uid|CapEff|NoNewPrivs|Seccomp):" /proc/1/status
```

```text
State:	S (sleeping)
Uid:	10002	10002	10002	10002
CapEff:	0000000000000000
NoNewPrivs:	1
Seccomp:	2
```

| Campo | Qué demuestra |
|---|---|
| `Uid` 10002 | No es `root` |
| `CapEff` en ceros | `cap_drop: [ALL]` funcionó: ningún permiso de administrador |
| `NoNewPrivs` 1 | No puede ganar permisos más tarde |
| `Seccomp` 2 | Docker filtra las llamadas al kernel que puede hacer |

## Paso 4. Detén un proceso, bien y mal

Crea `lab/job.py`:

```python
"""Trabajo de prueba: escribe una línea por segundo hasta que le piden terminar."""

import signal
import sys
import time

running = True


def stop(signum, frame):
    global running
    print("SIGTERM recibida: termino la vuelta actual y salgo")
    running = False


if "--graceful" in sys.argv:
    signal.signal(signal.SIGTERM, stop)

turn = 0
while running:
    turn += 1
    print(f"vuelta {turn}")
    time.sleep(1)

print("cerrado en orden")
```

**Cómo funciona:** `signal.signal` declara qué función se ejecuta al llegar `SIGTERM`. La función solo cambia `running`; el bucle termina su vuelta y sale. Sin `--graceful` no se declara nada.

Inicia los dos casos y espera tres segundos:

```bash
docker compose run -d --name job-a toolbox python3 job.py
docker compose run -d --name job-b toolbox python3 job.py --graceful
sleep 3
```

Detén cada uno midiendo el tiempo:

```bash
time docker stop job-a
time docker stop job-b
```

Mira el código de salida y las últimas líneas:

```bash
docker inspect -f "{{.State.ExitCode}}" job-a job-b
docker logs --tail 3 job-a
docker logs --tail 3 job-b
```

Resultado obtenido:

| | `job-a` | `job-b` |
|---|---|---|
| Tiempo en detenerse | 10,5 s | 0,7 s |
| Código | `137` | `0` |
| Última línea | `vuelta 15` | `cerrado en orden` |

`job-a` ignoró `SIGTERM` porque es el proceso 1 de su contenedor y no declaró qué hacer con ella. Bórralos:

```bash
docker rm job-a job-b
```

## Paso 5. Una contraseña en la línea de comandos

Inicia el trabajo con una contraseña **inventada** como argumento:

```bash
docker compose exec -d toolbox python3 job.py --password demo-1234
```

Ahora mira los procesos **como otro usuario**, el `10001` (`-u`):

```bash
docker compose exec -u 10001 toolbox ps -eo pid,user,args
docker compose exec -u 10001 toolbox cat /proc/1/environ
```

```text
    PID USER     COMMAND
      1 lab      sleep infinity
     19 lab      python3 job.py --password demo-1234
     25 10001    ps -eo pid,user,args
cat: /proc/1/environ: Permission denied
```

La contraseña está a la vista de un usuario que no tiene ningún permiso sobre ese proceso. En cambio, las variables de entorno se las niega: `Permission denied`. Ni una ni otra es buen sitio para un secreto; por eso los tuyos llegan en archivos.

## Paso 6. Choca con el límite de procesos

Crea `lab/spawn.py`:

```python
"""Abre procesos hijos sin parar hasta que el sistema se niega."""

import subprocess
import time

children = []
while len(children) < 1000:
    try:
        children.append(subprocess.Popen(["sleep", "60"]))
    except BlockingIOError as error:
        print(f"con {len(children)} hijos: {error}")
        break
time.sleep(20)
for child in children:
    child.terminate()
```

```bash
docker compose run --rm toolbox python3 spawn.py
```

```text
con 127 hijos: [Errno 11] Resource temporarily unavailable
```

El programa quería 1000 procesos. El límite lo frenó, y el resto del equipo no lo notó. Compruébalo con el servicio, que responde `200`:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/ready
```

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `service "toolbox" is not running` | Faltó `--profile lab` al encenderlo |
| `can't open file '/lab/job.py'` | El archivo no está en la carpeta `lab/` del proyecto |
| `The container name "/job-a" is already in use` | Quedó de un intento anterior: `docker rm -f job-a` |
| `mapping values are not allowed` | La sangría de `compose.yaml` no coincide con la del ejemplo |

## Resultado

Todos tus contenedores tienen límites, y tienes una caja de herramientas separada del servicio. Guarda el avance:

```bash
git add compose.yaml toolbox lab
git commit -m "Añade límites y caja de herramientas"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← cgroups: el límite de cada contenedor](../1-teoria/05-cgroups-y-limites.md) | [Práctica 2. CPU: uso, espera y freno →](02-cpu.md) |
