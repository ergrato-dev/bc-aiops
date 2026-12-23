# Práctica 3: atacar y defender tus consultas

**Objetivo:** provocar una inyección SQL y una condición de carrera en tu propia base de datos de prueba, y cerrarlas.

**Necesitas:** la práctica 2. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

> [!WARNING]
> Haz estas pruebas solo contra tu laboratorio. Atacar un sistema ajeno sin permiso escrito es un delito.

```bash
cd ~/aiops-biblioteca
mkdir -p service/lab
```

## Paso 1. Una consulta insegura

Crea `service/lab/injection.py`:

```python
"""Demostración: el mismo filtro escrito mal y escrito bien. Solo para la base de datos de prueba."""

import psycopg

from app.config import Settings


def insecure(connection, member_code):
    return connection.execute(f"SELECT id, member_code FROM loans WHERE member_code = '{member_code}'")


def secure(connection, member_code):
    return connection.execute("SELECT id, member_code FROM loans WHERE member_code = %s", (member_code,))


with psycopg.connect(Settings().conninfo(), autocommit=True) as connection:
    for code in ("AB-1234", "CD-5678"):
        connection.execute("INSERT INTO loans (book_id, member_code, due_on) VALUES (1, %s, now())", (code,))
    for value in ("AB-1234", "x' OR '1'='1", "x'; DELETE FROM loans; --"):
        print(f"\nvalor recibido: {value}")
        for function in (insecure, secure):
            try:
                print(f"  {function.__name__:8}", len(function(connection, value).fetchall()), "filas")
            except psycopg.Error as error:
                print(f"  {function.__name__:8}", type(error).__name__, "-", error.diag.message_primary)
```

Las dos funciones buscan préstamos por código de socio. `insecure` pega el valor en el texto; `secure` lo envía aparte.

## Paso 2. Atacarla

```bash
docker compose build service
docker compose run --rm --no-deps -e DB_NAME=service_test -e PYTHONPATH=/srv -v ./service/lab:/srv/lab:ro service python lab/injection.py
```

- `--no-deps`: no arranques otros servicios. PostgreSQL ya está en marcha.
- `-v ./service/lab:/srv/lab:ro`: monta la carpeta de demostraciones, que no forma parte de la imagen.
- `PYTHONPATH=/srv`: le dice a Python dónde buscar el paquete `app`.

```text
valor recibido: AB-1234
  insecure 2 filas
  secure   2 filas

valor recibido: x' OR '1'='1
  insecure 3 filas
  secure   0 filas

valor recibido: x'; DELETE FROM loans; --
  insecure InsufficientPrivilege - permission denied for table loans
  secure   0 filas
```

El préstamo de la práctica 2 también cuenta. Si repites verás más filas: cada ejecución añade dos préstamos.

| Valor | `insecure` | `secure` |
|---|---|---|
| Normal | Correcto | Correcto |
| `x' OR '1'='1` | Devuelve los préstamos de **todos** | No hay ningún socio con ese código |
| `x'; DELETE FROM loans; --` | Llega a ejecutar el `DELETE` | Lo trata como un código raro |

En el tercer caso, los datos se salvaron por el permiso que no diste en la migración. En el segundo no te salvó nada: `service_app` sí puede leer. **La solución es el parámetro; el permiso es la segunda barrera.**

## Paso 3. Que lo detecte una herramienta

**ruff** revisa código de Python sin ejecutarlo. Añádelo como herramienta de desarrollo:

```bash
cd ~/aiops-biblioteca/service
uv add --dev 'ruff==0.17.6'
```

Añade al final de `service/pyproject.toml`:

```toml
[tool.ruff]
line-length = 110

[tool.ruff.lint]
# E y F: errores; I: orden de imports; B: fallos frecuentes; S: seguridad.
select = ["E", "F", "I", "B", "S"]
```

```bash
uv run ruff check --output-format concise .
```

```text
lab/injection.py:9:31: S608 Possible SQL injection vector through string-based query construction
Found 1 error.
```

Encontró la línea exacta. En este archivo el fallo es intencionado, así que se declara la excepción solo para esa carpeta. Añade al final:

```toml
[tool.ruff.lint.per-file-ignores]
"lab/*" = ["S608"]
```

Ahora `uv run ruff check .` responde `All checks passed!`.

**¿Impacto?** ruff no lo ve todo: si el texto se arma en otra función, puede escapársele. Ayuda, pero no sustituye a la regla de usar siempre parámetros.

## Paso 4. Diez personas y un ejemplar

Crea `service/lab/race.py`:

```python
"""Demostración: diez personas piden a la vez el último ejemplar. Solo para la base de datos de prueba."""

from concurrent.futures import ThreadPoolExecutor

import psycopg

from app.config import Settings

BOOK = 3


def read_then_write(connection):
    available = connection.execute("SELECT available FROM books WHERE id = %s", (BOOK,)).fetchone()[0]
    if available == 0:
        return False
    connection.execute("UPDATE books SET available = %s WHERE id = %s", (available - 1, BOOK))
    return True


def single_statement(connection):
    return (
        connection.execute(
            "UPDATE books SET available = available - 1 WHERE id = %s AND available > 0 RETURNING id",
            (BOOK,),
        ).fetchone()
        is not None
    )


def attempt(function):
    with psycopg.connect(Settings().conninfo()) as connection:
        return function(connection)


for function in (read_then_write, single_statement):
    with psycopg.connect(Settings().conninfo()) as connection:
        connection.execute("UPDATE books SET available = 1 WHERE id = %s", (BOOK,))
    with ThreadPoolExecutor(10) as pool:
        lent = sum(pool.map(attempt, [function] * 10))
    print(f"{function.__name__}: había 1 ejemplar y se prestaron {lent}")
```

`ThreadPoolExecutor(10)` lanza diez hilos a la vez. Cada uno abre su conexión, como harían diez clientes.

```bash
cd ~/aiops-biblioteca
docker compose run --rm --no-deps -e DB_NAME=service_test -e PYTHONPATH=/srv -v ./service/lab:/srv/lab:ro service python lab/race.py
```

```text
read_then_write: había 1 ejemplar y se prestaron 4
single_statement: había 1 ejemplar y se prestaron 1
```

Repítelo varias veces. El primer número cambia (en nuestras tres ejecuciones salió 4, 4 y 3); el segundo siempre es 1. Un fallo que a veces aparece y a veces no es la señal típica de una carrera.

## Paso 5. El módulo de consultas

Crea `service/app/repository.py`, con todo lo aprendido:

```python
"""Consultas SQL. Los valores viajan siempre como parámetros, nunca dentro del texto."""

from psycopg import Connection


class NotFound(Exception):
    """El registro pedido no existe."""


class Conflict(Exception):
    """La petición es válida, pero el estado actual no la permite."""


def create_loan(connection: Connection, book_id: int, member_code: str, days: int) -> dict:
    # Comprobar y restar en la misma orden: dos peticiones a la vez no toman el mismo ejemplar.
    taken = connection.execute(
        "UPDATE books SET available = available - 1 WHERE id = %s AND available > 0 RETURNING id",
        (book_id,),
    ).fetchone()
    if taken is None:
        if connection.execute("SELECT 1 FROM books WHERE id = %s", (book_id,)).fetchone():
            raise Conflict("No quedan ejemplares disponibles")
        raise NotFound("El libro no existe")
    return connection.execute(
        """
        INSERT INTO loans (book_id, member_code, due_on)
        VALUES (%s, %s, (now() AT TIME ZONE 'UTC')::date + %s::integer)
        RETURNING *
        """,
        (book_id, member_code, days),
    ).fetchone()


def get_loan(connection: Connection, loan_id: int) -> dict:
    row = connection.execute("SELECT * FROM loans WHERE id = %s", (loan_id,)).fetchone()
    if row is None:
        raise NotFound("El préstamo no existe")
    return row


def list_loans(connection: Connection, member_code: str | None, after: int, limit: int) -> list[dict]:
    return connection.execute(
        """
        SELECT * FROM loans
        WHERE id > %(after)s
          AND (%(member_code)s::text IS NULL OR member_code = %(member_code)s)
        ORDER BY id LIMIT %(limit)s
        """,
        {"after": after, "member_code": member_code, "limit": limit},
    ).fetchall()


def return_loan(connection: Connection, loan_id: int) -> dict:
    row = connection.execute(
        """
        UPDATE loans SET returned_at = now()
        WHERE id = %s AND returned_at IS NULL
        RETURNING *
        """,
        (loan_id,),
    ).fetchone()
    if row is None:
        get_loan(connection, loan_id)
        raise Conflict("El préstamo ya se devolvió")
    connection.execute("UPDATE books SET available = available + 1 WHERE id = %s", (row["book_id"],))
    return row
```

**Lo nuevo:**

- Todo el SQL vive en un archivo. Revisar la seguridad de las consultas es leer este archivo.
- `create_loan` hace dos escrituras. Quien la llama abre la transacción, así que se guardan las dos o ninguna.
- `NotFound` y `Conflict` son errores propios. Este archivo no sabe nada de HTTP; la práctica 4 los convierte en `404` y `409`.
- `after` y `limit` reparten el listado en páginas. Sin límite, una petición podría pedir la tabla entera.
- `%(member_code)s::text IS NULL OR ...`: si no se envía el filtro, la condición no descarta ninguna fila. Así no hace falta armar el texto por partes.

```bash
cd ~/aiops-biblioteca/service
uv run ruff format .
uv run ruff check .
```

`ruff format` ordena espacios y saltos de línea.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `relation "loans" does not exist` | Falta migrar `service_test`: práctica 2, pasos 7 y 8 |
| `No module named 'app'` | Falta `-e PYTHONPATH=/srv` |
| `could not translate host name "postgres"` | PostgreSQL está detenido. Ejecuta `docker compose up -d --wait postgres` |
| `read_then_write` presta solo 1 | Tuviste suerte con los tiempos. Repite varias veces |

## Resultado

Sabes explotar los dos fallos y tu código no tiene ninguno:

```bash
cd ~/aiops-biblioteca
git add .
git status --short
git commit -m "feat: add safe queries for loans"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 2: usuarios con pocos permisos y migraciones](02-roles-y-migraciones.md) | [Práctica 4: el servicio con su base de datos →](04-servicio-con-base-de-datos.md) |
