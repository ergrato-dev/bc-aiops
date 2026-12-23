# Práctica 2: usuarios con pocos permisos y migraciones

**Objetivo:** quitarle a `centinela` el papel de administrador y crear las tablas del servicio con migraciones.

**Necesitas:** la práctica 1 y el `compose.yaml` de la semana 02. **Tiempo:** 90 min. **Carpeta:** `~/aiops-biblioteca`.

```bash
cd ~/aiops-biblioteca
mkdir -p db service/migrations
```

## Paso 1. Un archivo por contraseña

```bash
mkdir -m 700 secrets
sed -n 's/^POSTGRES_PASSWORD=//p' .env > secrets/postgres_password
for name in centinela_app service_owner service_app; do
  openssl rand -hex 24 > "secrets/${name}_password"
done
chmod 644 secrets/*
echo 'secrets/' >> .gitignore
printf 'secrets\nservice\n' >> .dockerignore
git check-ignore secrets/postgres_password
```

- `mkdir -m 700`: solo tú puedes entrar en la carpeta.
- `sed` copia la contraseña actual. PostgreSQL ya la guardó en su volumen; si pones otra, no podrás entrar.
- El bucle `for` crea tres contraseñas distintas: si una se filtra, las otras siguen a salvo.
- `chmod 644`: dentro del contenedor las lee el usuario 10001, que no eres tú. En tu equipo las protege la carpeta.

La última orden responde `secrets/postgres_password`: Git la ignora. Comprueba que se copió bien y borra el archivo antiguo:

```bash
test -s secrets/postgres_password && rm .env
wc -c secrets/*
```

Cada archivo tiene 49 caracteres: 48 de contraseña y un salto de línea.

## Paso 2. Los usuarios de base de datos

Crea `db/roles.sql`:

```sql
-- Crea los usuarios de base de datos y les da solo lo que necesitan.
-- Se puede ejecutar todas las veces que haga falta: lo que ya existe no se repite.
\set ON_ERROR_STOP on

-- psql lee cada contraseña de su archivo: no aparece en ningún comando.
\set centinela_password `cat /run/secrets/centinela_app_password`
\set owner_password `cat /run/secrets/service_owner_password`
\set app_password `cat /run/secrets/service_app_password`

SELECT format('CREATE ROLE %I', name)
FROM unnest(ARRAY['centinela_app', 'service_owner', 'service_app']) AS name
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = name) \gexec

ALTER ROLE centinela_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'centinela_password';
ALTER ROLE service_owner LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'owner_password';
ALTER ROLE service_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'app_password';

SELECT format('CREATE DATABASE %I OWNER service_owner', name)
FROM unnest(ARRAY['service', 'service_test']) AS name
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = name) \gexec

-- Por defecto cualquier usuario puede conectarse a cualquier base de datos.
REVOKE CONNECT, TEMPORARY ON DATABASE centinela, service, service_test FROM PUBLIC;
GRANT CONNECT ON DATABASE service, service_test TO service_app;
GRANT CONNECT ON DATABASE centinela TO centinela_app;

-- La tabla de centinela la crea el administrador; centinela solo la usa.
\ir schema.sql
GRANT SELECT, INSERT, UPDATE ON episodes TO centinela_app;
```

**Lo nuevo:**

- Las líneas que empiezan por `\` son órdenes de `psql`, no SQL.
- `\set nombre` guarda un valor. Entre acentos graves va un comando, y se usa su resultado.
- `\gexec` ejecuta como SQL cada línea que devuelve la consulta. PostgreSQL no tiene `CREATE ROLE IF NOT EXISTS`, y así se consigue lo mismo.
- `:'app_password'` inserta el valor entre comillas y con los caracteres especiales protegidos.
- `\ir` ejecuta otro archivo, buscado junto a este.

## Paso 3. El nuevo `compose.yaml`

Reemplaza el contenido de `compose.yaml`:

```yaml
# Bloque reutilizable: lo que recibe todo contenedor propio.
x-hardened: &hardened
  read_only: true
  cap_drop: [ALL]
  security_opt: ["no-new-privileges:true"]
  mem_limit: 256m

services:
  postgres:
    image: postgres:18.6-trixie
    environment:
      POSTGRES_USER: centinela
      POSTGRES_PASSWORD_FILE: /run/secrets/postgres_password
      POSTGRES_DB: centinela
    secrets: [postgres_password]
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

  # Crea usuarios y permisos, y termina. Es el único que usa la clave del administrador.
  db-roles:
    <<: *hardened
    image: postgres:18.6-trixie
    user: postgres
    command:
      - sh
      - -c
      - PGPASSWORD="$$(cat /run/secrets/postgres_password)" psql -XqAt -h postgres -U centinela -d centinela -f /db/roles.sql
    secrets: [postgres_password, centinela_app_password, service_owner_password, service_app_password]
    volumes:
      - ./db/roles.sql:/db/roles.sql:ro
      - ./schema.sql:/db/schema.sql:ro
    networks: [backend]
    depends_on:
      postgres:
        condition: service_healthy

  # Cambia las tablas del servicio como propietario, y termina.
  migrate:
    <<: *hardened
    build: ./service
    command: ["python", "-m", "app.migrate"]
    environment:
      DB_USER: service_owner
    secrets:
      - source: service_owner_password
        target: db_password
    networks: [backend]
    depends_on:
      db-roles:
        condition: service_completed_successfully

  service:
    <<: *hardened
    build: ./service
    secrets:
      - source: service_app_password
        target: db_password
    networks: [backend, edge]
    ports:
      - "127.0.0.1:8000:8000"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request as r; r.urlopen('http://127.0.0.1:8000/ready', timeout=3)"]
      interval: 5s
      timeout: 4s
      retries: 10
    depends_on:
      migrate:
        condition: service_completed_successfully

  test:
    <<: *hardened
    profiles: [test]
    build:
      context: ./service
      target: test
    # pytest necesita escribir archivos temporales; viven en memoria y desaparecen al terminar.
    tmpfs: [/tmp]
    environment:
      DB_NAME: service_test
    secrets:
      - source: service_app_password
        target: db_password
      - source: service_owner_password
        target: owner_password
    networks: [backend]
    depends_on:
      db-roles:
        condition: service_completed_successfully

  centinela:
    <<: *hardened
    profiles: [batch]
    build: .
    environment:
      PGHOST: postgres
      PGDATABASE: centinela
      PGUSER: centinela_app
    secrets:
      - source: centinela_app_password
        target: db_password
    volumes:
      # Solo el archivo que necesita: truth.csv no entra en el contenedor.
      - ./data/alerts.csv:/app/data/alerts.csv:ro
    networks: [backend]
    depends_on:
      db-roles:
        condition: service_completed_successfully

networks:
  # Sin salida a internet: aunque alguien tome un contenedor, no puede enviar datos fuera.
  backend:
    internal: true
  # Permite publicar el puerto en tu equipo, pero sin traducir direcciones: tampoco sale.
  edge:
    driver_opts:
      com.docker.network.bridge.enable_ip_masquerade: "false"

secrets:
  postgres_password:
    file: ./secrets/postgres_password
  centinela_app_password:
    file: ./secrets/centinela_app_password
  service_owner_password:
    file: ./secrets/service_owner_password
  service_app_password:
    file: ./secrets/service_app_password

volumes:
  postgres-data:
```

**Lo nuevo:**

| Elemento | Qué hace |
|---|---|
| `&hardened` y `<<: *hardened` | Define un bloque una vez y lo reutiliza. Nadie olvida una defensa al copiar |
| `secrets` | Monta cada archivo en `/run/secrets`, solo en los contenedores que lo piden |
| `target: db_password` | Nombre con el que lo ve el programa |
| `$$` | Un `$` para la shell del contenedor; con uno solo lo interpretaría Compose |
| `service_completed_successfully` | Espera a que un contenedor termine bien |
| `profiles` | El servicio solo arranca si lo pides por su nombre |
| `edge` | Red para publicar el puerto. Sin traducción de direcciones, lo que sale no recibe respuesta |

## Paso 4. `centinela` deja de ser administrador

En `store_episodes.py` borra `import os` y cambia el principio del bloque `with`. El programa ya no crea la tabla:

```python
    # Servidor, base de datos y usuario llegan en PGHOST, PGDATABASE y PGUSER.
    password = Path("/run/secrets/db_password").read_text(encoding="utf-8").strip()
    with psycopg.connect(password=password) as connection:
        with connection.cursor() as cursor:
            cursor.executemany(UPSERT, episodes)
```

En `Dockerfile`, la imagen ya no necesita la tabla:

```dockerfile
COPY *.py ./
```

```bash
docker compose run --build --rm centinela
docker compose exec postgres psql -U centinela -d centinela -c '\du'
```

```text
54 episodios procesados, 54 en la base de datos

                               List of roles
   Role name   |                         Attributes                         
---------------+------------------------------------------------------------
 centinela     | Superuser, Create role, Create DB, Replication, Bypass RLS
 centinela_app | 
 service_app   | 
 service_owner | 
```

Los mismos 54 episodios, ahora con un usuario sin ningún atributo especial.

## Paso 5. La configuración y el programa de migraciones

Añade las bibliotecas del servicio:

```bash
cd ~/aiops-biblioteca/service
uv add 'psycopg[binary]==3.3.9' 'psycopg-pool==3.3.3' 'pydantic-settings==2.16.3'
cd ..
```

Crea `service/app/config.py`:

```python
"""Configuración del servicio: variables de entorno y secretos leídos de archivos."""

from psycopg.conninfo import make_conninfo
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Compose deja cada secreto como archivo en esta carpeta: /run/secrets/db_password.
    model_config = SettingsConfigDict(secrets_dir="/run/secrets")

    db_host: str = "postgres"
    db_name: str = "service"
    db_user: str = "service_app"
    db_password: SecretStr
    db_pool_size: int = Field(default=5, ge=1, le=20)

    def conninfo(self) -> str:
        return make_conninfo(
            host=self.db_host,
            dbname=self.db_name,
            user=self.db_user,
            password=self.db_password.get_secret_value(),
            connect_timeout=3,
            # Una consulta de más de 2 s se cancela: no retiene la conexión para siempre.
            options="-c statement_timeout=2000",
        )
```

Crea `service/app/migrate.py`:

```python
"""Aplica las migraciones pendientes, en orden y todas en una sola transacción."""

import hashlib
from pathlib import Path

import psycopg

from app.config import Settings

MIGRATIONS = Path(__file__).parent.parent / "migrations"

CONTROL_TABLE = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version text PRIMARY KEY,
    checksum text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE schema_migrations IS 'Migraciones ya aplicadas a esta base de datos (semana 03)';
COMMENT ON COLUMN schema_migrations.version IS 'Nombre del archivo de migración';
COMMENT ON COLUMN schema_migrations.checksum IS 'SHA-256 del archivo al aplicarlo, en hexadecimal';
COMMENT ON COLUMN schema_migrations.applied_at IS 'Momento en que se aplicó, en UTC';
"""


def migrate(conninfo: str) -> list[str]:
    applied = []
    with psycopg.connect(conninfo) as connection:
        # Si dos procesos migran a la vez, el segundo espera a que termine el primero.
        connection.execute("SELECT pg_advisory_xact_lock(3)")
        connection.execute(CONTROL_TABLE)
        rows = connection.execute("SELECT version, checksum FROM schema_migrations")
        done = dict(rows.fetchall())
        for path in sorted(MIGRATIONS.glob("*.sql")):
            sql = path.read_text(encoding="utf-8")
            checksum = hashlib.sha256(sql.encode()).hexdigest()
            if path.name in done:
                if done[path.name] != checksum:
                    raise SystemExit(f"{path.name} cambió después de aplicarse: crea otra migración")
                continue
            connection.execute(sql)
            connection.execute(
                "INSERT INTO schema_migrations (version, checksum) VALUES (%s, %s)",
                (path.name, checksum),
            )
            applied.append(path.name)
    return applied


if __name__ == "__main__":
    print("migraciones aplicadas:", migrate(Settings().conninfo()) or "ninguna pendiente")
```

**Cómo funciona:** crea la tabla de control, mira qué archivos ya se aplicaron y ejecuta los que faltan. Todo ocurre en una transacción: si el tercero falla, los dos primeros se deshacen. El `checksum` detecta un archivo modificado después de aplicarse.

## Paso 6. La primera migración

Crea `service/migrations/001_create_books_and_loans.sql`:

```sql
CREATE TABLE books (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL,
    available integer NOT NULL CHECK (available >= 0)
);

COMMENT ON TABLE books IS 'Libros que se pueden prestar (semana 03)';
COMMENT ON COLUMN books.id IS 'Identificador del libro';
COMMENT ON COLUMN books.title IS 'Título del libro';
COMMENT ON COLUMN books.available IS 'Ejemplares disponibles ahora, nunca menos de 0';

CREATE TABLE loans (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id integer NOT NULL REFERENCES books (id),
    member_code text NOT NULL CHECK (member_code ~ '^[A-Z]{2}-[0-9]{4}$'),
    created_at timestamptz NOT NULL DEFAULT now(),
    returned_at timestamptz CHECK (returned_at >= created_at)
);

COMMENT ON TABLE loans IS 'Préstamos de libros (semana 03)';
COMMENT ON COLUMN loans.id IS 'Identificador del préstamo';
COMMENT ON COLUMN loans.book_id IS 'Libro prestado, de la tabla books';
COMMENT ON COLUMN loans.member_code IS 'Código interno del socio: dos letras, guion y cuatro cifras. Nunca su nombre ni su documento';
COMMENT ON COLUMN loans.created_at IS 'Momento del préstamo, en UTC';
COMMENT ON COLUMN loans.returned_at IS 'Momento de la devolución, en UTC; NULL si sigue prestado';

INSERT INTO books (title, available) VALUES
    ('Cien años de soledad', 5),
    ('La vorágine', 3),
    ('Rayuela', 1);

-- El servicio solo puede hacer lo que necesita: ni borrar filas ni cambiar títulos.
GRANT SELECT, UPDATE (available) ON books TO service_app;
GRANT SELECT, INSERT, UPDATE (returned_at) ON loans TO service_app;
```

Fíjate en las dos últimas órdenes: la migración crea la tabla **y** decide quién puede usarla.

## Paso 7. La imagen del servicio

Crea `service/Dockerfile`:

```dockerfile
FROM ubuntu:noble-20261120.1 AS base
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/opt/python UV_LINK_MODE=copy
WORKDIR /srv
COPY .python-version pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
RUN useradd --uid 10001 --no-create-home app
ENV PATH=/srv/.venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Etapa de pruebas: añade pytest y las pruebas. Nunca llega a producción.
FROM base AS test
RUN uv sync --locked
COPY app app
COPY migrations migrations
COPY tests tests
USER app
CMD ["python", "-m", "pytest", "-p", "no:cacheprovider", "-q"]

# Última etapa: la que se construye si no se pide otra.
FROM base AS runtime
COPY app app
COPY migrations migrations
USER app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
```

Es una construcción por **etapas**: `test` y `runtime` parten de `base`. pytest y las pruebas quedan fuera de la imagen que se publica, y un programa que no está no se puede atacar.

Crea `service/.dockerignore`:

```text
.venv
__pycache__
.pytest_cache
.ruff_cache
```

Aplica la migración en la base de datos de prueba:

```bash
docker compose run --build --rm -e DB_NAME=service_test migrate
```

```text
migraciones aplicadas: ['001_create_books_and_loans.sql']
```

`-e DB_NAME=service_test` cambia la base de datos solo en esta ejecución.

## Paso 8. Añadir una columna sin perder datos

Guarda un préstamo e intenta añadir una columna obligatoria:

```bash
docker compose exec postgres psql -U centinela -d service_test \
  -c "INSERT INTO loans (book_id, member_code) VALUES (1, 'AB-1234')" \
  -c "ALTER TABLE loans ADD COLUMN due_on date NOT NULL"
```

```text
INSERT 0 1
ERROR:  column "due_on" of relation "loans" contains null values
```

PostgreSQL no sabe qué fecha poner en el préstamo que ya existe. Díselo tú. Crea `service/migrations/002_add_due_on_to_loans.sql`:

```sql
-- 1. La columna nace vacía: los préstamos que ya existen no la tienen.
ALTER TABLE loans ADD COLUMN due_on date;

-- 2. Se rellena para ellos con la regla que se aplicaba: 14 días.
UPDATE loans SET due_on = (created_at AT TIME ZONE 'UTC')::date + 14;

-- 3. Ya no hay vacíos: ahora sí puede ser obligatoria.
ALTER TABLE loans ALTER COLUMN due_on SET NOT NULL;

COMMENT ON COLUMN loans.due_on IS 'Último día para devolver el libro, en UTC';
```

```bash
docker compose run --build --rm -e DB_NAME=service_test migrate
docker compose run --rm -e DB_NAME=service_test migrate
docker compose exec postgres psql -U centinela -d service_test \
  -c "SELECT id, member_code, created_at, due_on FROM loans"
```

```text
migraciones aplicadas: ['002_add_due_on_to_loans.sql']
migraciones aplicadas: ninguna pendiente
 id | member_code |          created_at           |   due_on   
----+-------------+-------------------------------+------------
  1 | AB-1234     | 2026-12-23 05:59:43.917492+00 | 2027-01-06
(1 row)
```

El préstamo sigue ahí, con su fecha. La segunda ejecución no hizo nada.

## Paso 9. Editar una migración aplicada

Cambia una palabra de un comentario en `001_create_books_and_loans.sql` y ejecuta:

```bash
docker compose run --build --rm -e DB_NAME=service_test migrate
```

```text
001_create_books_and_loans.sql cambió después de aplicarse: crea otra migración
```

Deshaz el cambio y repite: vuelve a decir `ninguna pendiente`.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `password authentication failed for user "centinela"` | `secrets/postgres_password` no es la contraseña con la que se creó el volumen. Recupérala de donde la guardaste |
| `secrets/... Permission denied` | Falta `chmod 644 secrets/*` |
| `migrate` dice que un archivo cambió y no lo tocaste | La imagen es antigua. Añade `--build` |
| `role "service_app" does not exist` | `db-roles` no terminó. Lee `docker compose logs db-roles` |

## Resultado

Tres usuarios con permisos mínimos y tablas que cambian sin perder datos:

```bash
git add .
git status --short
git commit -m "feat: add least-privilege roles and migrations"
```

En la lista no puede aparecer nada de `secrets/`.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 1: tu primera API](01-api-minima.md) | [Práctica 3: atacar y defender tus consultas →](03-consultas-seguras.md) |
