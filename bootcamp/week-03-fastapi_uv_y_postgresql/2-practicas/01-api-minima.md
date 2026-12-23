# Práctica 1: tu primera API

**Objetivo:** levantar una API que valida lo que recibe y perder sus datos a propósito.

**Necesitas:** `uv`, `curl` y `jq`, de la [preparación del entorno](../../../docs/setup-entorno.md). **Tiempo:** 60 min. **Carpeta:** `~/aiops-biblioteca/service`.

La biblioteca presta libros. Su servicio vive en una carpeta propia, separada de `centinela`: uno es el sistema operado y el otro es quien lo vigila.

## Paso 1. Crear el proyecto

```bash
mkdir -p ~/aiops-biblioteca/service/app
cd ~/aiops-biblioteca/service
uv init --bare --no-workspace --python 3.14.10 --name biblioteca-service
uv python pin 3.14.10
uv add 'fastapi==0.168.0' 'uvicorn==0.56.0' 'pydantic==2.14.3'
touch app/__init__.py
```

- `--no-workspace`: hay otro `pyproject.toml` en la carpeta de arriba. Sin esta opción, uv uniría los dos proyectos y compartirían `uv.lock`.
- `touch app/__init__.py` crea un archivo vacío que convierte `app` en un paquete de Python.

Comprueba que `uv.lock` está aquí:

```bash
ls -a
```

Debes ver `.python-version`, `.venv`, `app`, `pyproject.toml` y `uv.lock`.

## Paso 2. Escribir la API

Crea `app/main.py`:

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Biblioteca")

loans: dict[int, dict] = {}


class LoanIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    book_id: int = Field(ge=1)
    member_code: str = Field(pattern=r"^[A-Z]{2}-[0-9]{4}$")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/loans", status_code=201)
def create_loan(loan: LoanIn) -> dict:
    loan_id = len(loans) + 1
    loans[loan_id] = {"id": loan_id, **loan.model_dump()}
    return loans[loan_id]


@app.get("/loans/{loan_id}")
def get_loan(loan_id: int) -> dict:
    if loan_id not in loans:
        raise HTTPException(status_code=404, detail="El préstamo no existe")
    return loans[loan_id]
```

**Cómo funciona:**

- `loans` es un diccionario en memoria. En la práctica 4 lo sustituye PostgreSQL.
- `loan: LoanIn` le dice a FastAPI que lea el cuerpo de la petición y lo valide con esa clase.
- `loan_id: int` toma el valor de la ruta y lo convierte en número.
- `raise HTTPException` corta la función y responde con ese código.

## Paso 3. Ponerla en marcha

```bash
uv run uvicorn app.main:app --port 8010 --reload
```

- `app.main:app`: en el archivo `app/main.py`, la variable `app`.
- `--port 8010`: el puerto. Por defecto uvicorn escucha solo en `127.0.0.1`.
- `--reload`: reinicia al guardar un cambio. Solo para desarrollar.

```text
INFO:     Uvicorn running on http://127.0.0.1:8010 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

La terminal queda ocupada. **Abre otra** para los pasos siguientes.

## Paso 4. Pedir y crear

```bash
curl -s http://127.0.0.1:8010/health
```

```json
{"status":"ok"}
```

Crea un préstamo:

```bash
curl -si http://127.0.0.1:8010/loans \
  -H 'Content-Type: application/json' \
  -d '{"book_id": 1, "member_code": "AB-1234"}'
```

- `-s` oculta la barra de progreso e `-i` muestra las cabeceras de la respuesta.
- `-H` añade una cabecera.
- `-d` envía un cuerpo y cambia el método a `POST`.

```text
HTTP/1.1 201 Created
date: Wed, 23 Dec 2026 05:53:06 GMT
server: uvicorn
content-length: 44
content-type: application/json

{"id":1,"book_id":1,"member_code":"AB-1234"}
```

Consulta el que creaste y uno que no existe:

```bash
curl -s http://127.0.0.1:8010/loans/1
curl -s -w '\n%{http_code}\n' http://127.0.0.1:8010/loans/7
```

`-w` escribe datos al terminar; aquí, el código de estado.

```text
{"id":1,"book_id":1,"member_code":"AB-1234"}{"detail":"El préstamo no existe"}
404
```

## Paso 5. Enviar datos malos

Un nombre en lugar del código, y un campo que nadie pidió:

```bash
curl -s http://127.0.0.1:8010/loans \
  -H 'Content-Type: application/json' \
  -d '{"book_id": 1, "member_code": "Ana", "role": "admin"}' | jq -c '.detail[] | {loc, msg}'
```

```json
{"loc":["body","member_code"],"msg":"String should match pattern '^[A-Z]{2}-[0-9]{4}$'"}
{"loc":["body","role"],"msg":"Extra inputs are not permitted"}
```

La respuesta dice qué campo falla y por qué. Tu función no llegó a ejecutarse.

**Pruébalo:** borra la línea `model_config`, guarda y repite. El campo `role` se ignora sin avisar. Vuelve a ponerla.

## Paso 6. La documentación se escribe sola

Abre <http://127.0.0.1:8010/docs> en el navegador. FastAPI la genera a partir de tus tipos. Despliega `POST /loans` y mira que aparecen los campos y sus límites.

## Paso 7. Perder los datos

Guarda `app/main.py` otra vez, sin cambiar nada. En la primera terminal verás:

```text
WARNING:  StatReload detected changes in 'app/main.py'. Reloading...
```

Pide de nuevo el préstamo 1:

```text
{"detail":"El préstamo no existe"}
404
```

El proceso se reinició y la memoria se vació. Es el mismo problema que resolvió el volumen en la semana 02. Detén la API con `Ctrl+C`.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `address already in use` | Otro programa usa el puerto 8010. Cierra la otra terminal o usa `--port 8011` |
| `Could not import module "app.main"` | No estás en `~/aiops-biblioteca/service` |
| `uv.lock` no aparece en `service` | Faltó `--no-workspace`. Borra las líneas `[tool.uv.workspace]` del `pyproject.toml` de arriba y repite el paso 1 |
| `422` con `JSON decode error` | El JSON lleva comillas dobles dentro y simples fuera |

## Resultado

Una API que rechaza datos malos, pero que olvida todo al reiniciarse. Guárdala:

```bash
cd ~/aiops-biblioteca
git add service
git status --short
git commit -m "feat: add the first loans API"
```

`.venv` no debe aparecer en la lista.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Pruebas y salud del servicio](../1-teoria/05-pruebas-y-salud.md) | [Práctica 2: usuarios con pocos permisos y migraciones →](02-roles-y-migraciones.md) |
