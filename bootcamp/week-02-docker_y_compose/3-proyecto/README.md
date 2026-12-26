# Proyecto de la semana 02: `centinela` en contenedores

Tu `centinela` pasa a vivir en un contenedor sin privilegios y guarda los incidentes en PostgreSQL. **Tiempo:** 4 h.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Punto de partida

Partes de tu proyecto de la semana 01, con las 8 comprobaciones en verde. En `starter/` tienes:

| Archivo | ¿Lo modificas? | Qué es |
|---|:--:|---|
| `schema.sql` | Sí, `TODO 1` | La tabla `incidents`, sin clave primaria y casi sin descripciones |
| `store.py` | Sí, `TODO 2` | Guarda los incidentes, pero no sabe repetir |
| `compose.yaml` | Sí, `TODO 3` y `4` | Funciona a medias y es inseguro a propósito |
| `.env.example` | No | Los nombres de las variables, sin valores |
| `informe-02.md` | Sí | Tus decisiones |

El `Dockerfile` y el `.dockerignore` son los que escribiste en las prácticas.

![centinela y PostgreSQL en una red interna; centinela solo lee alerts.csv](../0-assets/03-red-volumen-y-limites.svg)

## Paso 1. Reunir los archivos

Cambia `gimnasio` por tu slug en todos los comandos:

```bash
cd ~/aiops-gimnasio
cp ~/bc-aiops/bootcamp/week-02-docker_y_compose/3-proyecto/starter/{schema.sql,store.py,compose.yaml,.env.example,informe-02.md} .
cp ~/aiops-biblioteca/{Dockerfile,.dockerignore} .
uv add 'psycopg[binary]==3.3.9'
```

`store.py` necesita pedirle los incidentes a `centinela.py` sin que este escriba un archivo. Abre `centinela.py` y separa las dos tareas de `main()`:

- Crea una función `detect() -> list[dict]` con las líneas que calculan `report`. En vez de guardarlo, lo devuelve.
- `main()` llama a `detect()`, escribe `incidents.json` y muestra el mensaje.

Comprueba que nada cambió:

```bash
uv run centinela.py
git diff --stat incidents.json
```

Debe decir `5 incidentes en incidents.json` y la segunda orden no debe mostrar nada: el resultado es idéntico.

## Paso 2. Generar la contraseña

```bash
printf '.env*\n!.env.example\n' >> .gitignore
echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" > .env
chmod 600 .env
git check-ignore .env
```

La última orden responde `.env`. No reutilices la contraseña de las prácticas: si una se filtra, la otra sigue a salvo.

## Paso 3. Ajustar el `Dockerfile`

Cambia el programa que se ejecuta al arrancar: `store.py` en lugar de `store_episodes.py`. Conserva la fecha fija de Ubuntu, los parches de `apt-get` y `USER app`. Constrúyela:

```bash
docker compose build centinela
```

## Paso 4. La tabla y la carga (`TODO 1` y `TODO 2`)

1. En `schema.sql`, elige la clave primaria. Pregúntate qué datos identifican el mismo incidente aunque lo cargues mañana otra vez. El campo `id` (`C-001`) se numera de nuevo en cada ejecución: no sirve.
2. Escribe `COMMENT ON COLUMN` para las cinco columnas que faltan: qué guarda, en qué unidad y qué valores admite.
3. En `store.py`, completa `UPSERT` con `ON CONFLICT`, como en la práctica 4. Las columnas entre paréntesis deben ser exactamente las de tu clave.

> [!NOTE]
> `CREATE TABLE IF NOT EXISTS` no modifica una tabla que ya existe. Si cambias la clave después de la primera carga, borra los datos de prueba con `docker compose down --volumes` y repite. En la semana 03 aprenderás a cambiar tablas sin perder datos.

## Paso 5. Un `compose.yaml` seguro (`TODO 3` y `TODO 4`)

Completa los dos servicios con lo que aprendiste en las prácticas 4 y 5:

| | `postgres` | `centinela` |
|---|---|---|
| Datos | Volumen con nombre | Solo `alerts.csv`, en solo lectura |
| Arranque | `healthcheck` | Espera a que PostgreSQL esté sano |
| Red | Interna, sin puertos publicados | La misma |
| Privilegios | `no-new-privileges` | Además, sin capacidades y con archivos de solo lectura |
| Memoria | Con límite | Con límite |

Antes de arrancar, pide a Compose que revise el archivo:

```bash
docker compose config --quiet
```

Si no responde nada, la sintaxis es correcta. Ahora ejecútalo dos veces:

```bash
docker compose run --rm centinela
docker compose run --rm centinela
```

Las dos terminan en:

```text
5 incidentes procesados, 5 en la base de datos
```

## Paso 6. Atacarlo

Entra con `docker compose run --rm centinela bash` y repite las cuatro pruebas de la [práctica 5](../2-practicas/05-seguridad-y-diagnostico.md#paso-1-medir-hasta-dónde-llega-un-intruso). Guarda las salidas para el informe. Si alguna sale adelante, vuelve al paso 5.

## Paso 7. Escribir el informe

Completa `informe-02.md`, borra las instrucciones entre `<!--` y `-->` y escribe al menos 120 palabras. La memoria se mide con:

```bash
docker stats --no-stream
```

> [!WARNING]
> No pegues tu contraseña en el informe ni en una captura. Una comprobación la busca en todos los archivos.

## Requisitos verificables

1. `Dockerfile` parte de Ubuntu 24.04 con fecha fija y la imagen se construye
2. `centinela` se ejecuta sin root
3. La contraseña vive solo en `.env`: ni en Git, ni en la imagen, ni en los archivos del proyecto
4. `centinela` arranca con sistema de archivos de solo lectura, sin capacidades y sin poder ganar privilegios
5. Ningún puerto queda publicado y la red de los contenedores no sale a internet
6. El contenedor recibe `alerts.csv` en solo lectura y no puede ver `truth.csv`
7. Todos los servicios tienen límite de memoria
8. PostgreSQL tiene healthcheck y `centinela` espera a que esté sano
9. Dos ejecuciones seguidas dejan los mismos 5 incidentes en la base de datos
10. Los incidentes siguen ahí después de borrar y recrear los contenedores
11. La tabla `incidents` y todas sus columnas tienen descripción
12. `informe-02.md` tiene tus respuestas en lugar de las instrucciones

Guarda primero tus cambios en Git y después ejecuta la verificación, que construye la imagen y borra y recrea los contenedores, pero no tus datos:

```bash
cd ~/aiops-gimnasio
git add .
git status --short
git commit -m "feat: run centinela in hardened containers"
cd ~/bc-aiops
ENTREGA=~/aiops-gimnasio ./scripts/verificar-semana.sh 02
```

En `git status` no puede aparecer `.env`.

## Entregar

Con las 12 comprobaciones en verde:

```bash
cd ~/aiops-gimnasio
git tag week-02
docker compose down
```

## Si quieres ir más lejos

Consigue que PostgreSQL funcione con `cap_drop: [ALL]` devolviéndole solo las capacidades que necesita con `cap_add`. Quita todas, lee el error en `docker compose logs postgres` y añade de una en una. Anota para qué sirve cada una.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 5: seguridad y diagnóstico](../2-practicas/05-seguridad-y-diagnostico.md) | [Libros gratuitos de la semana 02 →](../4-recursos/ebooks-free/README.md) |
