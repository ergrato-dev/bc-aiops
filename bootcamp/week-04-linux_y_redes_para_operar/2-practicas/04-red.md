# Práctica 4. DNS, TCP y HTTP

**Objetivo:** provocar un fallo en cada paso de una petición y reconocerlo por su mensaje.
**Necesitas:** la práctica 3 terminada y `toolbox` encendido.
**Tiempo:** 75 min.
**Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Quién resuelve los nombres

```bash
docker compose exec toolbox getent hosts postgres
docker compose exec toolbox dig +noall +answer +stats postgres
```

- `getent hosts` pregunta como lo haría cualquier programa.
- `dig` pregunta directamente a DNS. `+noall +answer +stats` deja solo la respuesta y las estadísticas.

```text
192.168.112.2   postgres
postgres.		600	IN	A	192.168.112.2
;; Query time: 3 msec
;; SERVER: 127.0.0.11#53(127.0.0.11) (UDP)
;; WHEN: Wed Dec 23 06:25:05 UTC 2026
```

La IP será distinta en tu equipo. Contesta `127.0.0.11`, el DNS que Docker pone dentro de cada contenedor y que conoce los nombres de los servicios de Compose. El `600` es el **TTL**: cuántos segundos se puede recordar la respuesta.

Pregunta por un nombre que no existe:

```bash
docker compose exec toolbox getent hosts no-existe
echo $?
```

No escribe nada y el código de salida es `2`.

## Paso 2. Un fallo por paso

Guarda en una variable de la terminal el formato de salida, para no repetirlo:

```bash
FORMATO='codigo=%{http_code} dns=%{time_namelookup} tcp=%{time_connect} total=%{time_total}\n'
```

Ejecuta las cinco peticiones, de una en una:

```bash
docker compose exec toolbox curl -sS -m 5 -o /dev/null -w "$FORMATO" http://service:8000/health
docker compose exec toolbox curl -sS -m 5 -o /dev/null -w "$FORMATO" http://no-existe:8000/
docker compose exec toolbox curl -sS -m 5 -o /dev/null -w "$FORMATO" http://service:8001/
docker compose exec toolbox curl -sS -m 5 -o /dev/null -w "$FORMATO" https://service:8000/health
docker compose exec toolbox curl -sS -m 5 -o /dev/null -w "$FORMATO" http://service:8000/nada
```

`-sS` oculta la barra de progreso pero no los errores, y `-m 5` limita la petición a cinco segundos.

| Petición | Salida obtenida | Paso que falla |
|---|---|---|
| `/health` | `codigo=200` | Ninguno |
| `no-existe` | `(6) Could not resolve host` | DNS |
| Puerto 8001 | `(7) Failed to connect`, con `dns` mayor que cero | TCP |
| `https` | `(35) … wrong version number` | TLS: el servicio no habla HTTPS |
| `/nada` | `codigo=404` | HTTP: la red está bien |

`codigo=000` significa que no hubo respuesta HTTP.

## Paso 3. El mensaje completo

El error `(7)` de `curl` es genérico. Pide el detalle con `-v` en dos casos: un puerto cerrado y una dirección de internet.

```bash
docker compose exec toolbox curl -v http://service:8001/ 2>&1 | grep "fail"
docker compose exec toolbox curl -v -m 5 https://1.1.1.1/ 2>&1 | grep "fail"
```

```text
* connect to 192.168.112.3 port 8001 from 192.168.112.4 port 46912 failed: Connection refused
* Immediate connect fail for 1.1.1.1: Network is unreachable
```

- `Connection refused`: la máquina existe y en ese puerto no escucha nadie.
- `Network is unreachable`: no hay camino. Es la red `backend` sin salida que creaste en la semana 03, haciendo su trabajo.

## Paso 4. El servidor que escucha y no atiende

Falta el caso más incómodo: el silencio. Crea `lab/stuck_server.py`:

```python
"""Servidor que escucha en el puerto 9000 y nunca atiende."""

import socket
import time

server = socket.create_server(("0.0.0.0", 9000), backlog=1)
print("escuchando en 9000 sin atender")
time.sleep(600)
```

**Cómo funciona:** abre el puerto con una cola mínima (`backlog=1`) y nunca llama a `accept`, la función que saca conexiones de la cola.

Inícialo, mira la cola, envía tres clientes en segundo plano y vuelve a mirar:

```bash
docker compose exec -d toolbox python3 stuck_server.py
docker compose exec toolbox ss -ltn
for i in 1 2 3; do docker compose exec -d toolbox curl -s -m 60 http://127.0.0.1:9000/; done
docker compose exec toolbox ss -ltn
```

La línea del puerto 9000, antes y después:

```text
LISTEN 0      1            0.0.0.0:9000       0.0.0.0:*
LISTEN 2      1            0.0.0.0:9000       0.0.0.0:*
```

`Recv-Q` pasó de 0 a 2: hay dos conexiones esperando y el máximo declarado es 1 (Linux admite una más). Prueba otro cliente:

```bash
docker compose exec toolbox curl -sS -m 3 -o /dev/null http://127.0.0.1:9000/
docker compose exec toolbox ss -tn state syn-sent
```

```text
curl: (28) Connection timed out after 3076 milliseconds
```

La segunda orden muestra al cliente que se quedó fuera: envió `SYN` y nadie contesta. El proceso existe, el puerto está abierto y aun así no hay servicio. Solo la cola lo delata.

Apágalo:

```bash
docker compose exec toolbox pkill -f stuck_server.py
```

## Paso 5. Tu superficie de ataque

¿Qué puertos abre tu servicio? Su imagen no tiene `ss`. En lugar de instalarlo, enciende tu caja de herramientas **dentro de su red**:

```bash
docker run --rm --network container:$(docker compose ps -q service) --cap-drop ALL aiops-biblioteca-toolbox ss -ltn
```

```text
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess
LISTEN 0      4096      127.0.0.11:42537      0.0.0.0:*
LISTEN 0      2048         0.0.0.0:8000       0.0.0.0:*
```

Uno es el DNS de Docker y el otro, tu API. Cualquier línea de más sería una pregunta que responder. `--network container:ID` comparte la red de otro contenedor: investigas sin modificarlo.

Mira ahora desde tu equipo:

```bash
docker compose ps --format "{{.Service}} {{.Ports}}"
```

`service` debe mostrar `127.0.0.1:8000->8000/tcp`. `postgres` muestra `5432/tcp` sin dirección ni flecha: no está publicado.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| Las peticiones no muestran `codigo=` | Abriste otra terminal: repite la línea `FORMATO=` |
| `Address already in use` en `stuck_server.py` | Quedó uno anterior. Termínalo con la orden de apagado del paso 4 |
| `No such image: aiops-biblioteca-toolbox` | Tu carpeta tiene otro nombre. Búscalo con `docker image ls` |

## Resultado

Ante un «no conecta», sabes en qué paso se rompió y qué puertos ofrece tu servicio.

```bash
git add lab
git commit -m "Añade la prueba de red"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 3. Memoria y disco](03-memoria-y-disco.md) | [Práctica 5. Un recolector mínimo →](05-recolector.md) |
