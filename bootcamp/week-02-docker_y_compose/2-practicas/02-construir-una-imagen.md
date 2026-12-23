# Práctica 2: construir una imagen

**Objetivo:** empaquetar el deduplicador de la semana 01 en una imagen propia que no usa root.

**Necesitas:** el proyecto `~/aiops-biblioteca` de la semana 01. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

```bash
cd ~/aiops-biblioteca
ls
```

Debes ver `deduplicate.py`, `read_alerts.py`, `data`, `pyproject.toml` y `.python-version` (este último con `ls -a`).

## Paso 1. Crear el archivo de bloqueo

```bash
uv lock
```

Crea `uv.lock`, que guarda la versión exacta y la huella de cada dependencia. Todavía no tienes ninguna, pero la imagen lo va a exigir desde el primer día.

## Paso 2. Decidir qué no entra

Crea `.dockerignore`:

```text
.git
.venv
.env*
__pycache__
data
```

- `.git` y `.env` pueden contener secretos.
- `.venv` se crea de nuevo dentro de la imagen.
- `data` cambia cada día y no es parte del programa.

## Paso 3. Escribir el Dockerfile

Crea `Dockerfile`, sin extensión:

```dockerfile
# Ubuntu 24.04 (noble) con fecha fija: la misma base en cada construcción.
FROM ubuntu:noble-20261120.1

# uv llega desde su imagen oficial, ya compilado.
COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /usr/local/bin/uv

# Python se instala fuera de /root para que lo pueda usar un usuario sin privilegios.
ENV UV_PYTHON_INSTALL_DIR=/opt/python UV_LINK_MODE=copy

WORKDIR /app

# Dependencias antes que el código: cambian menos y su capa se reutiliza.
COPY .python-version pyproject.toml uv.lock ./
RUN uv sync --locked

RUN useradd --uid 10001 --no-create-home app

COPY *.py ./
USER app

# "Python sin búfer": cada print aparece al instante en docker logs.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["/app/.venv/bin/python", "deduplicate.py"]
```

### Cómo funciona

- **`COPY --from`** trae solo el ejecutable de `uv`. No hace falta instalar `curl` ni descargar programas de internet durante la construcción.
- **`uv sync --locked`** instala Python y las dependencias de `uv.lock`. Si `uv.lock` no coincide con `pyproject.toml`, se detiene en vez de improvisar versiones.
- **`useradd`** crea el usuario `app`, sin carpeta personal. El número 10001 evita coincidir con un usuario real de tu equipo.
- **`USER app`** va después de copiar: los archivos quedan a nombre de root y `app` puede leerlos, pero no cambiarlos.
- **`PYTHONDONTWRITEBYTECODE`** evita que Python intente guardar archivos `.pyc` donde no tiene permiso.

## Paso 4. Construir

```bash
docker build -t centinela:0.1.0 .
```

`-t` pone nombre y etiqueta. El punto final es el contexto: esta carpeta. La primera vez tarda uno o dos minutos.

```bash
docker images centinela
docker history centinela:0.1.0
```

`docker history` muestra las capas. La mayor, de 113 MB, es `uv sync`: ahí está Python.

## Paso 5. Ejecutar y entender el fallo

```bash
docker run --rm centinela:0.1.0
```

```text
FileNotFoundError: [Errno 2] No such file or directory: 'data/alerts.csv'
```

Es correcto: dejaste `data` fuera. Móntala al arrancar, en solo lectura:

```bash
docker run --rm -v "$PWD/data:/app/data:ro" centinela:0.1.0
```

La primera línea debe ser:

```text
565 alertas -> 54 episodios
```

El mismo resultado que en la semana 01, ahora sin depender del Python de tu equipo. `$PWD` es la ruta de tu carpeta actual.

## Paso 6. Comprobar que no es root

```bash
docker run --rm centinela:0.1.0 id
docker run --rm centinela:0.1.0 touch /app/intruso
```

```text
uid=10001(app) gid=10001(app) groups=10001(app)
touch: cannot touch '/app/intruso': Permission denied
```

El programa no puede modificar su propio código. Si alguien lo engaña, tampoco.

## Paso 7. Ver la caché

Añade una línea en blanco al final de `deduplicate.py` y construye otra vez:

```bash
echo >> deduplicate.py
docker build -t centinela:0.1.0 . 2>&1 | grep -E 'CACHED|COPY \*'
```

Todas las etapas dicen `CACHED` salvo `COPY *.py ./`. La construcción tarda un par de segundos porque las dependencias no se tocaron.

Deshaz el cambio con `git restore deduplicate.py`.

## Paso 8. Publicar un puerto solo para ti

Python trae un servidor web de pruebas. Arráncalo con un puerto publicado en `127.0.0.1`:

```bash
docker run -d --rm --name web -p 127.0.0.1:8000:8000 centinela:0.1.0 /app/.venv/bin/python -m http.server 8000
sleep 2
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/
docker ps --filter name=web --format '{{.Ports}}'
docker stop web
```

```text
200
127.0.0.1:8000->8000/tcp
```

`curl` hace una petición web y `200` significa «correcto». La segunda línea es la que debes vigilar: `127.0.0.1` al principio quiere decir que solo entra tu equipo. Si vieras `0.0.0.0`, entraría cualquiera que alcance tu equipo por la red.

## Resultado

```bash
git add Dockerfile .dockerignore uv.lock
git commit -m "feat: package the deduplicator in an image"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 1: tu primer contenedor](01-primer-contenedor.md) | [Práctica 3: datos que sobreviven →](03-datos-que-sobreviven.md) |
