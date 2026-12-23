# Práctica 4: todo junto con Compose

**Objetivo:** guardar los episodios en PostgreSQL con una sola orden, sin duplicarlos al repetir.

**Necesitas:** la imagen de la práctica 2. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

```bash
cd ~/aiops-biblioteca
```

## Paso 1. Añadir el conector

Python necesita una biblioteca para hablar con PostgreSQL: `psycopg`.

```bash
uv add 'psycopg[binary]==3.3.9'
```

`[binary]` pide la variante ya compilada. `uv` actualiza `pyproject.toml` y `uv.lock`.

## Paso 2. Describir la tabla

Crea `schema.sql`:

```sql
CREATE TABLE IF NOT EXISTS episodes (
    service text NOT NULL,
    name text NOT NULL,
    first_seen timestamptz NOT NULL,
    last_seen timestamptz NOT NULL,
    severity text NOT NULL CHECK (severity IN ('critical', 'warning')),
    alert_count integer NOT NULL CHECK (alert_count > 0),
    PRIMARY KEY (service, name, first_seen)
);

COMMENT ON TABLE episodes IS 'Alertas repetidas unidas en un episodio (semana 02)';
COMMENT ON COLUMN episodes.service IS 'Servicio que emitió la alerta';
COMMENT ON COLUMN episodes.name IS 'Nombre de la alerta';
COMMENT ON COLUMN episodes.first_seen IS 'Primera alerta del episodio, en UTC';
COMMENT ON COLUMN episodes.last_seen IS 'Última alerta del episodio, en UTC';
COMMENT ON COLUMN episodes.severity IS 'Gravedad: critical o warning';
COMMENT ON COLUMN episodes.alert_count IS 'Número de alertas unidas, mínimo 1';
```

### Lo nuevo

- **`IF NOT EXISTS`** permite ejecutar el archivo muchas veces.
- **`timestamptz`** guarda un instante exacto, sin dudas de zona horaria.
- **`CHECK`** rechaza valores imposibles. Es la última barrera si el programa falla o alguien envía datos manipulados.
- **`PRIMARY KEY` con tres columnas:** un episodio se reconoce por su servicio, su nombre y su hora de inicio.
- **`COMMENT ON`** guarda la explicación dentro de la base de datos, donde la encontrará quien la consulte dentro de un año.

## Paso 3. Guardar los episodios

Crea `store_episodes.py`:

```python
"""Guarda los episodios en PostgreSQL. Se puede ejecutar varias veces sin duplicar."""

import os
from pathlib import Path

import psycopg

from deduplicate import deduplicate
from read_alerts import read_alerts

UPSERT = """
INSERT INTO episodes (service, name, first_seen, last_seen, severity, alert_count)
VALUES (%(service)s, %(name)s, %(first_seen)s, %(last_seen)s, %(severity)s, %(count)s)
ON CONFLICT (service, name, first_seen)
DO UPDATE SET last_seen = excluded.last_seen, alert_count = excluded.alert_count
"""


def main() -> None:
    episodes = deduplicate(read_alerts(Path("data/alerts.csv")))
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        connection.execute(Path("schema.sql").read_text(encoding="utf-8"))
        with connection.cursor() as cursor:
            cursor.executemany(UPSERT, episodes)
        total = connection.execute("SELECT count(*) FROM episodes").fetchone()[0]
    print(f"{len(episodes)} episodios procesados, {total} en la base de datos")


if __name__ == "__main__":
    main()
```

### Cómo funciona

- **`DATABASE_URL`** llega del entorno. El código no conoce la contraseña.
- **`%(service)s`** es un hueco. `psycopg` envía el valor separado de la orden, así que un nombre de servicio con SQL dentro se guarda como texto y no se ejecuta.
- **`ON CONFLICT … DO UPDATE`**: si el episodio ya existe, lo actualiza. `excluded` es la fila que intentabas insertar.
- **`with psycopg.connect`** confirma todo al terminar bien. Si algo falla a mitad, no guarda nada.

> [!WARNING]
> Nunca armes SQL con `f"... {valor}"`. Un valor manipulado podría borrar la tabla: es la **inyección SQL**, uno de los ataques más antiguos y todavía de los más dañinos. Una alerta es un dato externo y no se debe confiar en él.

## Paso 4. Cambiar la imagen

En `Dockerfile` cambia dos líneas. La de copia:

```dockerfile
COPY *.py schema.sql ./
```

Y la última:

```dockerfile
CMD ["/app/.venv/bin/python", "store_episodes.py"]
```

## Paso 5. Generar la contraseña

Primero la protección y después el secreto, en ese orden:

```bash
printf '.env*\n!.env.example\n' >> .gitignore
echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" > .env
chmod 600 .env
git check-ignore .env
```

La última orden debe responder `.env`: Git lo ignora. Si no responde nada, revisa `.gitignore` antes de seguir.

- `.env*` ignora también las copias, como `.env.bak`. `!.env.example` es la excepción: ese sí se guarda.
- `openssl rand -hex 24` genera 24 bytes al azar, escritos con 48 caracteres.
- `chmod 600` deja leer y escribir solo a tu usuario.

## Paso 6. Escribir `compose.yaml`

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
    healthcheck:
      # Por TCP: durante la primera carga PostgreSQL solo atiende por socket local.
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "centinela", "-d", "centinela"]
      interval: 5s
      timeout: 3s
      retries: 10
    mem_limit: 512m

  centinela:
    build: .
    environment:
      DATABASE_URL: postgresql://centinela:${POSTGRES_PASSWORD}@postgres:5432/centinela
    volumes:
      - ./data:/app/data:ro
    depends_on:
      postgres:
        condition: service_healthy
    mem_limit: 256m

volumes:
  postgres-data:
```

### Cómo funciona

- **`${POSTGRES_PASSWORD:?...}`** lee `.env`. Si falta la variable, Compose se detiene con ese mensaje en lugar de arrancar sin contraseña.
- **`@postgres:5432`** usa el nombre del servicio como dirección.
- **Sin `ports`:** nadie entra a la base de datos desde fuera de la red de Compose.
- **`depends_on` con `service_healthy`** sustituye al `sleep 10`.

## Paso 7. Levantarlo

```bash
docker compose up -d --build
docker compose ps -a
```

Verás a PostgreSQL pasar por `Waiting` y `Healthy` antes de que arranque `centinela`. Después:

| Servicio | Estado esperado |
|---|---|
| `centinela` | `Exited (0)`: hizo su trabajo y terminó |
| `postgres` | `Up … (healthy)` y `5432/tcp`, sin dirección delante: no está publicado |

```bash
docker compose logs centinela
```

La salida termina en `54 episodios procesados, 54 en la base de datos`.

## Paso 8. Comprobar que no duplica

```bash
docker compose run --rm centinela
```

Vuelve a decir 54 y 54. Sin `ON CONFLICT`, habría fallado por clave duplicada.

## Paso 9. Preguntar a los datos

```bash
docker compose exec postgres psql -U centinela -c "SELECT name, alert_count FROM episodes ORDER BY alert_count DESC LIMIT 3"
```

```text
      name      | alert_count 
----------------+-------------
 QueueBacklog   |          46
 HighLatency    |          44
 DiskAlmostFull |          41
(3 rows)
```

Y las descripciones que escribiste:

```bash
docker compose exec postgres psql -U centinela -P pager=off -c '\d+ episodes'
```

La columna `Description` las muestra.

## Paso 10. Apagar y volver

```bash
docker compose down
docker compose up -d --wait postgres
docker compose exec postgres psql -U centinela -c "SELECT count(*) FROM episodes"
```

Siguen los 54. `--wait` no devuelve el control hasta que el servicio está sano.

## Si algo falla

| Mensaje | Causa y solución |
|---|---|
| `define POSTGRES_PASSWORD en .env` | Falta `.env` o no estás en la carpeta del proyecto |
| `password authentication failed for user "centinela"` | Cambiaste la contraseña después de crear el volumen. Solo se aplica al crearlo. Lo verás en la práctica 5 |
| `service "centinela" is not running` | Usaste `exec` con una tarea que ya terminó. Usa `docker compose run --rm centinela` |

## Resultado

```bash
git add .
git status --short
```

Comprueba que `.env` **no** aparece en la lista. Entonces:

```bash
git commit -m "feat: store episodes in PostgreSQL with Compose"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 3: datos que sobreviven](03-datos-que-sobreviven.md) | [Práctica 5: seguridad y diagnóstico →](05-seguridad-y-diagnostico.md) |
