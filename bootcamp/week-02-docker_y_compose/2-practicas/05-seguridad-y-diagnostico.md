# Práctica 5: seguridad y diagnóstico

**Objetivo:** atacar tu propio contenedor, cerrarle caminos, analizar su imagen y diagnosticar tres fallos.

**Necesitas:** la práctica 4 funcionando. **Tiempo:** 90 min. **Carpeta:** `~/aiops-biblioteca`.

> [!IMPORTANT]
> Prueba ataques solo en sistemas tuyos o con permiso escrito. Aquí todo ocurre en tu laboratorio.

## Paso 1. Medir hasta dónde llega un intruso

Imagina que alguien logra ejecutar órdenes dentro de `centinela`. Entra como lo haría esa persona:

```bash
cd ~/aiops-biblioteca
docker compose run --rm centinela bash
```

Ya dentro, prueba cuatro cosas, una a una:

```bash
id -un
echo prueba > /tmp/x && echo "pude escribir"
ls data
/app/.venv/bin/python -c "import socket; socket.create_connection(('example.com', 443), 5); print('salí a internet')"
exit
```

| Prueba | Resultado | Qué significa |
|---|---|---|
| Usuario | `app` | Bien: no es root |
| Escribir en `/tmp` | `pude escribir` | Puede guardar herramientas |
| Ver `data` | `alerts.csv  truth.csv` | Ve un archivo que el programa no necesita |
| Conectar fuera | `salí a internet` | Puede llevarse los datos |

Tres caminos abiertos. Los cierras ahora.

## Paso 2. Cerrar los caminos

Sustituye `compose.yaml` por esta versión:

```yaml
services:
  postgres:
    image: postgres:18.6-trixie
    environment:
      POSTGRES_USER: centinela
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?define POSTGRES_PASSWORD en .env}
      POSTGRES_DB: centinela
    volumes:
      - postgres-data:/var/lib/postgresql
    networks: [backend]
    healthcheck:
      # Por TCP: durante la primera carga PostgreSQL solo atiende por socket local.
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "centinela", "-d", "centinela"]
      interval: 5s
      timeout: 3s
      retries: 10
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m

  centinela:
    build: .
    environment:
      DATABASE_URL: postgresql://centinela:${POSTGRES_PASSWORD}@postgres:5432/centinela
    volumes:
      # Solo el archivo que necesita: truth.csv no entra en el contenedor.
      - ./data/alerts.csv:/app/data/alerts.csv:ro
    networks: [backend]
    depends_on:
      postgres:
        condition: service_healthy
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 256m

networks:
  # Sin salida a internet: aunque alguien tome un contenedor, no puede enviar datos fuera.
  backend:
    internal: true

volumes:
  postgres-data:
```

### Lo nuevo

- **`./data/alerts.csv`** monta un archivo, no la carpeta.
- **`read_only: true`** deja todo el sistema de archivos del contenedor en solo lectura.
- **`cap_drop: [ALL]`** quita los permisos especiales del kernel.
- **`no-new-privileges`** impide ganar permisos después de arrancar.
- **`internal: true`** crea una red sin salida a internet.

## Paso 3. Repetir el ataque

```bash
docker compose up -d --wait postgres
docker compose run --rm centinela bash
```

Repite las cuatro pruebas del paso 1. Ahora:

```text
app
bash: /tmp/x: Read-only file system
alerts.csv
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

Sal con `exit` y comprueba lo más importante, que el programa sigue funcionando:

```bash
docker compose run --rm centinela
```

```text
54 episodios procesados, 54 en la base de datos
```

Una defensa solo sirve si el servicio sigue trabajando con ella.

## Paso 4. Ver lo que no has resuelto

```bash
docker inspect aiops-biblioteca-postgres-1 --format '{{json .Config.Env}}' | grep -o 'POSTGRES_PASSWORD=....'
```

Aparecen los primeros cuatro caracteres de tu contraseña; sin el recorte saldría entera. Quien pueda usar Docker en este equipo puede leerla.

```bash
docker compose exec postgres psql -U centinela -c "SELECT rolname, rolsuper FROM pg_roles WHERE rolname = 'centinela'"
```

```text
  rolname  | rolsuper 
-----------+----------
 centinela | t
(1 row)
```

`t` es *true*: `centinela` es superusuario y podría borrar cualquier tabla. Apunta los dos riesgos: los necesitas en el informe del proyecto.

## Paso 5. Analizar la imagen

**Grype** es un analizador de vulnerabilidades. Lo ejecutas en un contenedor y le das la imagen como archivo. Así no necesita el socket de Docker, que le daría control de tu equipo.

```bash
docker save -o centinela.tar centinela:0.1.0
docker run --rm -v "$PWD/centinela.tar:/image.tar:ro" -v grype-db:/db -e GRYPE_DB_CACHE_DIR=/db anchore/grype:v0.122.1 docker-archive:/image.tar -q --only-fixed | grep -E 'NAME|High|Critical'
```

La primera vez descarga su lista de vulnerabilidades y tarda unos minutos. `--only-fixed` muestra solo las que ya tienen parche. El 23 de diciembre de 2026 salía esto (columnas recortadas):

```text
NAME      INSTALLED                FIXED IN                 TYPE    VULNERABILITY    SEVERITY
python    3.14.10                  3.14.11                  binary  CVE-2026-119170  High
login     1:4.13+dfsg1-4ubuntu3.2  1:4.13+dfsg1-4ubuntu3.4  deb     CVE-2026-150246  High
passwd    1:4.13+dfsg1-4ubuntu3.2  1:4.13+dfsg1-4ubuntu3.4  deb     CVE-2026-150246  High
libc-bin  2.39-0ubuntu8.12         2.39-0ubuntu8.13         deb     CVE-2026-136270  High
libc6     2.39-0ubuntu8.12         2.39-0ubuntu8.13         deb     CVE-2026-136270  High
```

Tu lista será distinta: cada día se publican vulnerabilidades nuevas.

## Paso 6. Corregir lo que se puede

Cuatro de las cinco son paquetes de Ubuntu (`deb`) con parche. En `Dockerfile`, justo después de `FROM`, añade:

```dockerfile
# Parches de seguridad publicados después de la fecha de la imagen base.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
```

- `apt-get update` descarga la lista de paquetes y `upgrade` instala las versiones corregidas.
- El último trozo borra la lista, que ya no hace falta.

**¿Impacto?** La imagen crece y dos construcciones en días distintos pueden no ser idénticas. A cambio, no sale a producción con fallos que ya tienen arreglo.

```bash
docker build -t centinela:0.2.0 .
docker save -o centinela.tar centinela:0.2.0
docker run --rm -v "$PWD/centinela.tar:/image.tar:ro" -v grype-db:/db -e GRYPE_DB_CACHE_DIR=/db anchore/grype:v0.122.1 docker-archive:/image.tar -q --only-fixed | grep -E 'NAME|High|Critical'
rm centinela.tar
```

Quedó una: la de Python.

> [!NOTE]
> Docker guarda en caché la capa de `apt-get` y no volverá a buscar parches por su cuenta. Para renovarla, construye con `docker build --no-cache`.

## Paso 7. Decidir sobre lo que queda

La [ficha de CVE-2026-119170](https://nvd.nist.gov/vuln/detail/CVE-2026-119170) dice que solo afecta a quien usa OpenSSL en modo FIPS, un modo especial que exigen algunas administraciones. Tu imagen no lo activa.

Una decisión bien escrita ocupa tres líneas:

> **CVE-2026-119170 (Python 3.14.10): se acepta.** Solo afecta con OpenSSL en modo FIPS, que no usamos. Se corrige al actualizar Python. Revisión: en 30 días.

Lo contrario, «salía en rojo y lo ignoré», no es una decisión.

## Paso 8. Diagnosticar tres fallos

### Fallo A: sin memoria

```bash
docker run --name gloton --memory 64m centinela:0.2.0 /app/.venv/bin/python -c "bytearray(200_000_000)"
docker inspect gloton --format 'OOMKilled={{.State.OOMKilled}} código={{.State.ExitCode}}'
docker rm gloton
```

```text
OOMKilled=true código=137
```

Pide 200 MB con un límite de 64. El programa no deja ningún mensaje: el kernel lo mata sin avisar. `OOMKilled` (*out of memory*) distingue este 137 del que viste en la práctica 1.

### Fallo B: la base de datos no está

```bash
docker compose stop postgres
docker compose run --rm --no-deps centinela 2>&1 | tail -1
```

```text
psycopg.OperationalError: failed to resolve host 'postgres': [Errno -3] Temporary failure in name resolution
```

`--no-deps` evita que Compose arranque PostgreSQL. El mensaje habla de nombres, no de base de datos: un contenedor detenido desaparece del DNS de Docker. Ante un fallo de *name resolution*, mira primero si el destino está en marcha.

### Fallo C: la contraseña cambió

```bash
docker compose down
cp .env .env.bak
echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" > .env
docker compose run --rm centinela 2>&1 | tail -1
```

El mensaje contiene `password authentication failed for user "centinela"`. PostgreSQL guardó la primera contraseña en el volumen al crearlo; `.env` solo cuenta esa primera vez. Restaura la buena:

```bash
docker compose down
mv .env.bak .env
docker compose run --rm centinela
```

Para cambiarla de verdad hay que hacerlo dentro de PostgreSQL con `ALTER ROLE` y después en `.env`.

## Resultado

```bash
docker compose down
git add .
git status --short
git commit -m "feat: harden the containers"
```

Antes del commit, comprueba que en la lista no hay `.env`, `.env.bak` ni `centinela.tar`.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 4: todo junto con Compose](04-compose.md) | [Proyecto de la semana 02: `centinela` en contenedores →](../3-proyecto/README.md) |
