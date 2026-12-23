# Práctica 5: pruebas que fallan cuando deben

**Objetivo:** automatizar lo que comprobaste a mano y demostrar que las pruebas detectan errores.

**Necesitas:** la práctica 4. **Tiempo:** 60 min. **Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Las herramientas

```bash
cd ~/aiops-biblioteca/service
uv add --dev 'pytest==9.1.1' 'httpx==0.28.1'
mkdir -p tests
```

`--dev` las marca como herramientas de desarrollo: `uv sync --no-dev` las deja fuera de la imagen que se publica.

En `service/pyproject.toml`, reemplaza el bloque `per-file-ignores` y añade el de pytest:

```toml
[tool.ruff.lint.per-file-ignores]
"lab/*" = ["S608"]
"tests/*" = ["S101", "S608"]

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

`S101` avisa del uso de `assert`, que en las pruebas es lo normal.

## Paso 2. La preparación

Crea `service/tests/conftest.py`. pytest lo carga solo, por su nombre:

```python
"""Preparación común: base de datos de prueba migrada y limpia antes de cada prueba."""

from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app
from app.migrate import migrate


@pytest.fixture(scope="session")
def owner():
    """Conexión del propietario: prepara datos. El servicio nunca la usa."""
    settings = Settings()
    # Las pruebas borran datos: se niegan a trabajar en una base de datos que no sea de prueba.
    if not settings.db_name.endswith("_test"):
        pytest.exit(f"{settings.db_name} no es una base de datos de prueba", returncode=2)
    password = Path("/run/secrets/owner_password").read_text(encoding="utf-8").strip()
    conninfo = psycopg.conninfo.make_conninfo(settings.conninfo(), user="service_owner", password=password)
    migrate(conninfo)
    with psycopg.connect(conninfo, autocommit=True) as connection:
        yield connection


@pytest.fixture
def client(owner):
    owner.execute("TRUNCATE loans RESTART IDENTITY")
    owner.execute("UPDATE books SET available = 3")
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def app_connection():
    """Conexión con el mismo usuario que el servicio."""
    with psycopg.connect(Settings().conninfo()) as connection:
        yield connection
```

**Cómo funciona:**

- `owner` usa el usuario propietario, porque limpiar las tablas exige permisos que el servicio no tiene.
- `client` recibe `owner` por su nombre: pytest ve el parámetro y ejecuta esa fixture antes.
- `scope="session"` la prepara una sola vez para todas las pruebas.
- La comprobación de `_test` protege los datos reales.

## Paso 3. Las pruebas de funcionamiento

Crea `service/tests/test_loans.py`:

```python
from concurrent.futures import ThreadPoolExecutor

import pytest

LOAN = {"book_id": 1, "member_code": "AB-1234"}


def test_create_and_read(client):
    created = client.post("/loans", json=LOAN)
    assert created.status_code == 201
    assert client.get(created.headers["Location"]).json() == created.json()


@pytest.mark.parametrize(
    "change",
    [
        {"book_id": 0},
        {"book_id": 10**20},
        {"member_code": "Ana Pérez"},
        {"days": 31},
        {"role": "admin"},
    ],
)
def test_rejects_invalid_input(client, change):
    assert client.post("/loans", json=LOAN | change).status_code == 422


def test_unknown_book_and_loan(client):
    assert client.post("/loans", json=LOAN | {"book_id": 999}).status_code == 404
    assert client.get("/loans/999").status_code == 404


def test_return_gives_the_copy_back_once(client, owner):
    url = client.post("/loans", json=LOAN).headers["Location"] + "/return"
    assert [client.post(url).status_code for _ in range(2)] == [200, 409]
    assert owner.execute("SELECT available FROM books WHERE id = 1").fetchone() == (3,)


def test_last_copy_is_lent_only_once(client, owner):
    owner.execute("UPDATE books SET available = 1 WHERE id = 1")
    with ThreadPoolExecutor(10) as pool:
        codes = list(pool.map(lambda _: client.post("/loans", json=LOAN).status_code, range(10)))
    assert sorted(codes) == [201] + [409] * 9
```

- `@pytest.mark.parametrize` repite la prueba con cada valor de la lista.
- `LOAN | change` une dos diccionarios; si una clave se repite, gana el segundo.

## Paso 4. Las pruebas de seguridad

Crea `service/tests/test_security.py`:

```python
import psycopg
import pytest


def test_filter_is_not_sql(client):
    client.post("/loans", json={"book_id": 1, "member_code": "AB-1234"})
    attack = client.get("/loans", params={"member_code": "x' OR '1'='1"})
    assert attack.status_code == 200
    assert attack.json() == []


@pytest.mark.parametrize(
    "statement",
    [
        "DELETE FROM loans",
        "DROP TABLE loans",
        "UPDATE books SET title = 'x'",
        "CREATE TABLE intruder (id integer)",
        "SELECT * FROM schema_migrations",
    ],
)
def test_service_user_cannot(client, app_connection, statement):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        app_connection.execute(statement)


def test_every_table_and_column_has_a_comment(owner):
    missing = owner.execute("""
        SELECT c.relname, a.attname
        FROM pg_class c
        JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
        WHERE c.relkind = 'r' AND c.relnamespace = 'public'::regnamespace
          AND (obj_description(c.oid, 'pg_class') IS NULL
               OR col_description(c.oid, a.attnum) IS NULL)
    """).fetchall()
    assert missing == []


def test_internal_errors_do_not_leak(client, owner):
    owner.execute("ALTER TABLE loans RENAME TO loans_hidden")
    try:
        response = client.get("/loans")
    finally:
        owner.execute("ALTER TABLE loans_hidden RENAME TO loans")
    assert response.status_code == 500
    assert "loans" not in response.text
```

`pytest.raises` exige que la orden falle con ese error. Si el usuario **puede** borrar, la prueba falla.

## Paso 5. Ejecutarlas

```bash
cd ~/aiops-biblioteca
docker compose run --build --rm test
```

```text
.................                                                        [100%]
17 passed, 1 warning in 0.37s
```

Cada punto es una prueba superada. El aviso dice que una versión futura de las herramientas de prueba cambiará `httpx` por otra biblioteca. Hoy no afecta: las versiones están fijadas.

## Paso 6. Romper el código a propósito

**Quita la comprobación de existencias.** En `repository.py`, dentro de `create_loan`, borra `AND available > 0` y repite la orden del paso 5:

```text
E         At index 1 diff: 500 != 409
FAILED tests/test_loans.py::test_last_copy_is_lent_only_once - assert [201, 5...
1 failed, 16 passed, 1 warning in 0.38s
```

`CHECK (available >= 0)` impidió el dato falso, pero quien llama recibe un `500` en vez de saber que no quedan ejemplares. **Deshaz el cambio.**

**Amplía un permiso.** Crea `service/migrations/003_grant.sql` con esta línea y repite:

```sql
GRANT DELETE ON loans TO service_app;
```

```text
E       Failed: DID NOT RAISE InsufficientPrivilege
FAILED tests/test_security.py::test_service_user_cannot[DELETE FROM loans] - ...
1 failed, 16 passed, 1 warning in 0.39s
```

Ninguna función del servicio cambió, así que sin esta prueba nadie se habría enterado. Borra el archivo y deshaz el permiso en la base de datos de prueba:

```bash
rm service/migrations/003_grant.sql
docker compose exec postgres psql -U centinela -d service_test \
  -c "DELETE FROM schema_migrations WHERE version = '003_grant.sql'" \
  -c "REVOKE DELETE ON loans FROM service_app"
```

**Apunta a la base de datos real:**

```bash
docker compose run --rm -e DB_NAME=service test
```

```text
!!!!!!! _pytest.outcomes.Exit: service no es una base de datos de prueba !!!!!!!
```

Se negó antes de borrar nada.

Repite el paso 5 y comprueba que vuelven a pasar las 17.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `No usable temporary directory` | Falta `tmpfs: [/tmp]` en el servicio `test` |
| `No such file ... owner_password` | Falta el segundo secreto del servicio `test` |
| Las pruebas no ven tu cambio | Falta `--build` |
| `003_grant` sigue afectando | No ejecutaste la orden que deshace el permiso |

## Resultado

17 pruebas que has visto fallar. Guarda y apaga el laboratorio, porque el proyecto usa el mismo puerto:

```bash
cd ~/aiops-biblioteca/service
uv run ruff format .
uv run ruff check .
cd ..
git add .
git status --short
git commit -m "test: cover loans, races and permissions"
docker compose down
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 4: el servicio con su base de datos](04-servicio-con-base-de-datos.md) | [Proyecto de la semana 03: el servicio de tu dominio →](../3-proyecto/README.md) |
