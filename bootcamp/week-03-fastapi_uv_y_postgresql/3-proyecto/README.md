# Proyecto de la semana 03: el servicio de tu dominio

Construyes el servicio que `centinela` vigilará durante el resto del bootcamp. **Tiempo:** 4 h.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Punto de partida

Partes de tu proyecto de la semana 02, con sus 12 comprobaciones en verde y la etiqueta `week-02`. En `starter/` tienes:

| Archivo | ¿Lo modificas? | Qué es |
|---|:--:|---|
| `service/tests/conftest.py` | No | Prepara la base de datos de prueba |
| `service/tests/test_contract.py` | No | El contrato que cumple cualquier dominio |
| `informe-03.md` | Sí | Tus decisiones y tus ataques |

El resto lo adaptas de las prácticas. Los ejemplos usan `gimnasio`: reservas (`bookings`) de clases con cupo (`sessions`).

> [!NOTE]
> Algunas comprobaciones de la semana 02 dejarán de pasar, porque `.env` desaparece y ahora hay un puerto publicado. Tu entrega anterior sigue en la etiqueta `week-02`.

## Paso 1. Describir tu dominio

Todos los servicios del bootcamp tienen la misma forma: un **recurso** que se crea y una **existencia limitada** que se agota.

| Dominio | Recurso | Existencia limitada |
|---|---|---|
| Biblioteca | `loans` | Ejemplares de cada libro |
| Gimnasio | `bookings` | Cupos de cada clase |

Decide cuál es la tuya: asientos, habitaciones, unidades, turnos. Copia los archivos, con tu slug en lugar de `gimnasio`:

```bash
cd ~/aiops-gimnasio
cp -r ~/bc-aiops/bootcamp/week-03-fastapi_uv_y_postgresql/3-proyecto/starter/. .
mkdir -p db service/app service/migrations
cp ~/aiops-biblioteca/db/roles.sql db/
cp ~/aiops-biblioteca/compose.yaml compose.yaml
cd service
cp ~/aiops-biblioteca/service/{Dockerfile,.dockerignore,.python-version,pyproject.toml} .
cp ~/aiops-biblioteca/service/app/{__init__,config,migrate}.py app/
sed -i 's/biblioteca-service/gimnasio-service/' pyproject.toml
uv lock
```

Amplía `dominio.json` con dos claves nuevas:

```json
{
  "slug": "gimnasio",
  "resource": "bookings",
  "operation": "create_booking",
  "stock": {"table": "sessions", "field": "session_id"},
  "example": {"session_id": 1, "member_code": "GY-1234"}
}
```

- `stock`: la tabla con la existencia y el campo de la petición que la señala. La tabla debe tener las columnas `id` y `available`.
- `example`: un cuerpo válido, solo con los campos **obligatorios**. El contrato lo usa para crear.

## Paso 2. Las contraseñas

Repite el [paso 1 de la práctica 2](../2-practicas/02-roles-y-migraciones.md) dentro de tu proyecto. Genera contraseñas nuevas: no copies las de `biblioteca`.

## Paso 3. Roles y Compose

1. En `db/roles.sql`, la última línea da permisos sobre `episodes`. Tu tabla es `incidents`.
2. En `compose.yaml`, el contrato necesita leer tu dominio. Añade al servicio `test`:

```yaml
    volumes:
      - ./dominio.json:/srv/dominio.json:ro
```

3. En `store.py`, haz el mismo cambio que en `store_episodes.py`: sin `DATABASE_URL` y sin ejecutar `schema.sql`.
4. En el `Dockerfile` de la raíz, deja de copiar `schema.sql`.

Comprueba que `centinela` sigue funcionando:

```bash
cd ~/aiops-gimnasio
docker compose run --build --rm centinela
```

```text
5 incidentes procesados, 5 en la base de datos
```

## Paso 4. Las migraciones

Escribe al menos dos:

1. `001_...sql`: las dos tablas, con `CHECK (available >= 0)`, `REFERENCES`, descripciones, datos iniciales y los `GRANT` mínimos.
2. `002_...sql`: una columna **obligatoria** nueva en tu recurso, en tres pasos, sin perder las filas anteriores.

Da existencias amplias en los datos iniciales, de 100 o más: cada verificación gasta una.

Decide qué guardas de la persona. Un código interno basta; ni nombre, ni documento, ni teléfono. En un dominio de salud, tampoco el motivo de la cita ni el diagnóstico.

## Paso 5. Las consultas

Escribe `service/app/repository.py` con crear, consultar una y listar. Todos los valores van como parámetros. Crear comprueba y resta en una sola orden.

El listado necesita `limit`, con un máximo, y al menos un filtro de texto.

## Paso 6. La API

Escribe `models.py` y `main.py`. El contrato exige:

| Operación | Códigos |
|---|---|
| `POST /tu-recurso` | `201` con cabecera `Location`, `404`, `409`, `422` |
| `GET /tu-recurso` | `200`, `422` |
| `GET /tu-recurso/{id}` | `200`, `404`, `422` |
| `GET /health` | `200` aunque falte PostgreSQL |
| `GET /ready` | `200` o `503` |

La ruta es el valor de `resource`, tal como está en `dominio.json`.

## Paso 7. Las pruebas

```bash
docker compose run --build --rm test
```

Lee cada fallo desde la primera línea que empieza por `E`. Cuando el contrato pase, añade al menos 3 pruebas tuyas en otro archivo, por ejemplo `service/tests/test_bookings.py`, sobre reglas que solo existen en tu dominio.

> [!TIP]
> No cambies el contrato para que pase. La verificación lo compara con el original.

## Paso 8. Todo junto

Si `biblioteca` sigue en marcha, apágala antes: usa el mismo puerto.

```bash
cd ~/aiops-biblioteca && docker compose down
cd ~/aiops-gimnasio
docker compose up -d --build --wait
curl -s http://127.0.0.1:8000/ready
```

## Paso 9. El informe

Ataca tu servicio de tres formas y completa `informe-03.md` con salidas reales. Ideas: una inyección en el filtro, un campo de más, un número enorme, diez peticiones a la vez, `DELETE` con el usuario del servicio. No pegues contraseñas en el informe.

## Requisitos verificables

1. Todo el sistema arranca con una sola orden y `service` queda sano
2. El contrato pasa completo y sus pruebas no están modificadas
3. Hay al menos 3 pruebas tuyas, además del contrato
4. Por el puerto real, crear responde `201` y el recurso creado se puede consultar
5. Con PostgreSQL detenido, `/health` responde `200` y `/ready` responde `503`; al volver, el servicio se recupera sin reiniciarse
6. Las 4 contraseñas están solo en `secrets/`, son distintas y no llegan a Git, al entorno ni a la imagen
7. Ni `centinela` ni el servicio son administradores, y el servicio no puede entrar en la base de datos de `centinela`
8. Ninguna consulta se construye pegando texto
9. Hay al menos 2 migraciones y repetirlas no cambia nada
10. Solo se publica el servicio, solo en `127.0.0.1`, y su contenedor no sale a internet
11. Todos los contenedores propios son de solo lectura, sin capacidades, sin root y con límite de memoria
12. `centinela` sigue guardando 5 incidentes, ahora sin ser administrador
13. `informe-03.md` tiene tus respuestas en lugar de las instrucciones

Guarda primero tus cambios en Git y después ejecuta la verificación. Detiene PostgreSQL unos segundos y crea un registro de ejemplo:

```bash
cd ~/aiops-gimnasio
git add .
git status --short
git commit -m "feat: add the domain service with least privilege"
cd ~/bc-aiops
ENTREGA=~/aiops-gimnasio ./scripts/verificar-semana.sh 03
```

En `git status` no puede aparecer nada de `secrets/`.

## Entregar

Con las 13 comprobaciones en verde:

```bash
cd ~/aiops-gimnasio
git tag week-03
docker compose down
```

## Si quieres ir más lejos

Haz que repetir un `POST` no cree dos registros. El cliente envía una cabecera `Idempotency-Key` con un valor único, tú la guardas en una columna `UNIQUE` y, si llega repetida, devuelves el registro que ya existe. Escribe antes la prueba.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 5: pruebas que fallan cuando deben](../2-practicas/05-pruebas.md) | [Libros gratuitos de la semana 03 →](../4-recursos/ebooks-free/README.md) |
