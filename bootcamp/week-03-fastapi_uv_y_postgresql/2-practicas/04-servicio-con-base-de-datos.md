# Práctica 4: el servicio con su base de datos

**Objetivo:** unir la API con PostgreSQL, ponerla en un contenedor sin salida a internet y ver qué hace cuando la base de datos se cae.

**Necesitas:** las prácticas 1 a 3. **Tiempo:** 75 min. **Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Los modelos

Crea `service/app/models.py`:

```python
"""Forma de los datos que entran y salen por la API."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

# Mayor entero que cabe en una columna integer de PostgreSQL.
MAX_ID = 2_147_483_647


class LoanIn(BaseModel):
    # Un campo que no está en esta lista se rechaza, no se ignora en silencio.
    model_config = ConfigDict(extra="forbid")

    book_id: int = Field(ge=1, le=MAX_ID)
    member_code: str = Field(pattern=r"^[A-Z]{2}-[0-9]{4}$")
    days: int = Field(default=14, ge=1, le=30)


class LoanOut(BaseModel):
    id: int
    book_id: int
    member_code: str
    created_at: datetime
    due_on: date
    returned_at: datetime | None
```

`datetime | None` significa «una fecha o nada»: el préstamo puede no haberse devuelto.

## Paso 2. La API completa

Reemplaza `service/app/main.py`:

```python
"""API de préstamos de la biblioteca."""

import logging
from contextlib import asynccontextmanager
from typing import Annotated

import psycopg
from fastapi import FastAPI, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app import repository
from app.config import Settings
from app.models import MAX_ID, LoanIn, LoanOut

logger = logging.getLogger("uvicorn.error")
LoanId = Annotated[int, Path(ge=1, le=MAX_ID)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    with ConnectionPool(
        settings.conninfo(),
        min_size=1,
        max_size=settings.db_pool_size,
        timeout=2,
        check=ConnectionPool.check_connection,
        kwargs={"row_factory": dict_row},
        open=True,
    ) as pool:
        app.state.pool = pool
        yield


app = FastAPI(title="Biblioteca", version="0.3.0", lifespan=lifespan)


@app.exception_handler(repository.NotFound)
def not_found(request: Request, error: repository.NotFound) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.exception_handler(repository.Conflict)
def conflict(request: Request, error: repository.Conflict) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request: Request, error: psycopg.OperationalError) -> JSONResponse:
    # El detalle queda en el log del servidor; quien llama solo sabe que puede reintentar.
    logger.error("base de datos no disponible: %s", error)
    return JSONResponse({"detail": "Servicio no disponible"}, 503, headers={"Retry-After": "5"})


@app.get("/health")
def health() -> dict:
    """El proceso está vivo. No consulta la base de datos."""
    return {"status": "ok"}


@app.get("/ready")
def ready(request: Request) -> dict:
    """Puede atender: la base de datos responde."""
    with request.app.state.pool.connection() as connection:
        connection.execute("SELECT 1")
    return {"status": "ready"}


@app.post("/loans", status_code=201)
def create_loan(loan: LoanIn, request: Request, response: Response) -> LoanOut:
    # El with confirma la transacción al salir y la deshace si hay una excepción.
    with request.app.state.pool.connection() as connection:
        row = repository.create_loan(connection, **loan.model_dump())
    response.headers["Location"] = f"/loans/{row['id']}"
    return row


@app.get("/loans")
def list_loans(
    request: Request,
    member_code: str | None = None,
    after: Annotated[int, Query(ge=0, le=MAX_ID)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[LoanOut]:
    with request.app.state.pool.connection() as connection:
        return repository.list_loans(connection, member_code, after, limit)


@app.get("/loans/{loan_id}")
def get_loan(loan_id: LoanId, request: Request) -> LoanOut:
    with request.app.state.pool.connection() as connection:
        return repository.get_loan(connection, loan_id)


@app.post("/loans/{loan_id}/return")
def return_loan(loan_id: LoanId, request: Request) -> LoanOut:
    with request.app.state.pool.connection() as connection:
        return repository.return_loan(connection, loan_id)
```

**Cómo funciona:**

- `lifespan` se ejecuta al arrancar, espera en `yield` y continúa al apagar. Aquí abre y cierra el pool de conexiones.
- `Annotated[int, Path(ge=1, le=MAX_ID)]` une un tipo con sus límites para un valor de la ruta. `Query` hace lo mismo con los que van detrás de `?`.
- `@app.exception_handler` convierte un error de Python en una respuesta. Los errores de base de datos dan `503` sin detalles, y el detalle va al log.
- `check=ConnectionPool.check_connection` comprueba cada conexión antes de prestarla. Tras una caída de PostgreSQL, las conexiones viejas se descartan.

## Paso 3. Arrancarlo todo

```bash
cd ~/aiops-biblioteca
docker compose up -d --build --wait
docker compose ps -a --format 'table {{.Service}}\t{{.Status}}'
```

```text
SERVICE    STATUS
db-roles   Exited (0) 2 seconds ago
migrate    Exited (0) 19 seconds ago
postgres   Up About a minute (healthy)
service    Up 18 seconds (healthy)
```

`Exited (0)` es lo correcto para `db-roles` y `migrate`: hicieron su trabajo y ya no están. Las contraseñas del administrador y del propietario solo se usan durante esos segundos.

## Paso 4. Usarlo

```bash
curl -si http://127.0.0.1:8000/loans \
  -H 'Content-Type: application/json' \
  -d '{"book_id": 1, "member_code": "AB-1234"}'
```

```text
HTTP/1.1 201 Created
date: Wed, 23 Dec 2026 05:44:18 GMT
content-length: 128
content-type: application/json
location: /loans/1

{"id":1,"book_id":1,"member_code":"AB-1234","created_at":"2026-12-23T05:44:19.018869Z","due_on":"2027-01-06","returned_at":null}
```

`location` indica dónde está el préstamo. No aparece `server: uvicorn`: `--no-server-header` evita anunciar qué programa usas.

El libro 3 tiene un solo ejemplar. Pídelo dos veces:

```bash
curl -s http://127.0.0.1:8000/loans -H 'Content-Type: application/json' \
  -d '{"book_id": 3, "member_code": "AB-1234"}'
curl -s -w ' %{http_code}\n' http://127.0.0.1:8000/loans -H 'Content-Type: application/json' \
  -d '{"book_id": 3, "member_code": "CD-5678"}'
```

La segunda respuesta es:

```text
{"detail":"No quedan ejemplares disponibles"} 409
```

Devuélvelo dos veces. Usa el `id` que te dio la primera petición; aquí es el 2:

```bash
curl -s -X POST http://127.0.0.1:8000/loans/2/return
curl -s -w ' %{http_code}\n' -X POST http://127.0.0.1:8000/loans/2/return
```

La segunda vez responde `{"detail":"El préstamo ya se devolvió"} 409`. Sin esa comprobación, repetir la petición crearía ejemplares de la nada.

## Paso 5. Mirar como un atacante

**¿Se ve la contraseña desde fuera?**

```bash
docker inspect aiops-biblioteca-service-1 --format '{{json .Config.Env}}'
```

```json
["PATH=/srv/.venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin","UV_PYTHON_INSTALL_DIR=/opt/python","UV_LINK_MODE=copy","PYTHONUNBUFFERED=1","PYTHONDONTWRITEBYTECODE=1"]
```

No hay ninguna contraseña.

**¿Puede el servicio enviar datos a internet?**

```bash
docker compose exec service python -c \
  "import socket; socket.create_connection(('1.1.1.1', 443), 4)" 2>&1 | tail -1
```

```text
TimeoutError: timed out
```

No puede, aunque su puerto está publicado en tu equipo. `1.1.1.1` es una dirección pública que sí responde desde tu terminal.

**¿Qué puede hacer su usuario en la base de datos?** Esta orden entra como `service_app`:

```bash
docker compose run --rm --no-deps db-roles sh -c '
  export PGPASSWORD=$(cat /run/secrets/service_app_password)
  psql -XAt -h postgres -U service_app -d service -c "DELETE FROM loans"
  psql -XAt -h postgres -U service_app -d service -c "DROP TABLE loans"
  psql -XAt -h postgres -U service_app -d centinela -c "SELECT 1"'
```

```text
ERROR:  permission denied for table loans
ERROR:  must be owner of table loans
psql: error: connection to server at "postgres" (192.168.112.2), port 5432 failed: FATAL:  permission denied for database "centinela"
DETAIL:  User does not have CONNECT privilege.
```

Quien tome el servicio no puede borrar préstamos ni leer lo que sabe `centinela`.

## Paso 6. Tirar la base de datos

```bash
docker compose stop postgres
for path in health ready loans; do
  curl -s -w ' %{http_code} %{time_total}s\n' "http://127.0.0.1:8000/$path"
done
```

```text
{"status":"ok"} 200 0.002650s
{"detail":"Servicio no disponible"} 503 2.002388s
{"detail":"Servicio no disponible"} 503 2.002779s
```

- `/health` responde: el proceso está vivo y reiniciarlo no arreglaría nada.
- Las otras dos tardan 2 segundos, el `timeout` del pool, y dicen que no hay servicio. No cuentan por qué.

El porqué está en el log:

```bash
docker compose logs --no-log-prefix service | tail -4
```

```text
ERROR:    base de datos no disponible: couldn't get a connection after 2.00 sec
```

Levántala y espera unos segundos:

```bash
docker compose start postgres
sleep 8
curl -s -w ' %{http_code}\n' http://127.0.0.1:8000/ready
```

```text
{"status":"ready"} 200
```

El servicio se recuperó sin que lo tocaras.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `container ... is unhealthy` | Lee `docker compose logs service` |
| `db_password Field required` | El secreto no llegó. Revisa `target: db_password` en `compose.yaml` |
| `port is already allocated` | Otro programa usa el puerto 8000. Míralo con `docker ps` |
| Un cambio en el código no se nota | Falta `--build` |
| `500` al crear | Falta un permiso o una migración. El log lo dice |

## Resultado

Un servicio que conserva datos, limita daños y falla con orden:

```bash
git add .
git status --short
git commit -m "feat: run the loans service on PostgreSQL"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 3: atacar y defender tus consultas](03-consultas-seguras.md) | [Práctica 5: pruebas que fallan cuando deben →](05-pruebas.md) |
