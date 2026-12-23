# Práctica 3: datos que sobreviven

**Objetivo:** arrancar PostgreSQL, perder sus datos a propósito y conservarlos con un volumen.

**Necesitas:** la práctica 1. **Tiempo:** 60 min. **Carpeta:** cualquiera; no se crean archivos.

**PostgreSQL** es una base de datos: guarda tablas y responde preguntas escritas en **SQL**. Aquí aprendes lo justo; la semana 03 lo trata a fondo.

## Paso 1. Arrancarlo sin volumen

```bash
docker run -d --name pg-prueba -e POSTGRES_PASSWORD=solo-para-probar postgres:18.6-trixie
docker logs pg-prueba 2>&1 | tail -1
```

`-e` define una variable de entorno. Repite la segunda orden hasta que veas `database system is ready to accept connections`.

> [!NOTE]
> Una contraseña escrita en la terminal queda en el historial. Vale para una prueba de diez minutos sin puerto publicado, y para nada más.

## Paso 2. Crear una tabla

`psql` es el cliente de PostgreSQL y ya viene en la imagen:

```bash
docker exec pg-prueba psql -U postgres -c "CREATE TABLE notes (id integer PRIMARY KEY, body text NOT NULL)"
docker exec pg-prueba psql -U postgres -c "INSERT INTO notes VALUES (1, 'primera'), (2, 'segunda')"
docker exec pg-prueba psql -U postgres -c "SELECT * FROM notes"
```

```text
CREATE TABLE
INSERT 0 2
 id |  body   
----+---------
  1 | primera
  2 | segunda
(2 rows)
```

| Palabra | Qué hace |
|---|---|
| `CREATE TABLE` | Crea una tabla con sus columnas |
| `PRIMARY KEY` | El valor identifica la fila y no se puede repetir |
| `NOT NULL` | El valor es obligatorio |
| `INSERT` | Añade filas |
| `SELECT` | Las lee |

## Paso 3. Probar la clave primaria

```bash
docker exec pg-prueba psql -U postgres -c "INSERT INTO notes VALUES (1, 'repetida')"
```

```text
ERROR:  duplicate key value violates unique constraint "notes_pkey"
DETAIL:  Key (id)=(1) already exists.
```

La base de datos defiende la regla aunque tu programa tenga un error. Recuerda este mensaje: en la práctica 4 lo aprovechas para no duplicar episodios.

## Paso 4. Perder los datos

```bash
docker rm -f pg-prueba
docker run -d --name pg-prueba -e POSTGRES_PASSWORD=solo-para-probar postgres:18.6-trixie
sleep 10
docker exec pg-prueba psql -U postgres -c "SELECT * FROM notes"
```

```text
ERROR:  relation "notes" does not exist
```

Contenedor nuevo, datos nuevos: ninguno. En una empresa esto sería un incidente grave.

## Paso 5. Conservarlos con un volumen

```bash
docker rm -f pg-prueba
docker volume create pg-datos
docker run -d --name pg-prueba -e POSTGRES_PASSWORD=solo-para-probar -v pg-datos:/var/lib/postgresql postgres:18.6-trixie
sleep 10
docker exec pg-prueba psql -U postgres -c "CREATE TABLE notes (id integer PRIMARY KEY, body text NOT NULL)"
docker exec pg-prueba psql -U postgres -c "INSERT INTO notes VALUES (1, 'sobrevivo')"
```

Borra el contenedor y crea otro con el mismo volumen:

```bash
docker rm -f pg-prueba
docker run -d --name pg-prueba -e POSTGRES_PASSWORD=solo-para-probar -v pg-datos:/var/lib/postgresql postgres:18.6-trixie
sleep 10
docker exec pg-prueba psql -U postgres -c "SELECT * FROM notes"
```

Esta vez la fila `sobrevivo` sigue ahí. Los datos viven en el volumen, no en el contenedor.

> [!NOTE]
> La carpeta es `/var/lib/postgresql`. Muchos tutoriales usan `/var/lib/postgresql/data`, que era la de las versiones anteriores a la 18.

## Paso 6. Limpiar

> [!CAUTION]
> `docker volume rm` borra los datos para siempre. Aquí son de prueba.

```bash
docker rm -f pg-prueba
docker volume rm pg-datos
```

## Si algo falla

| Mensaje | Qué hacer |
|---|---|
| `connection to server on socket … failed` | PostgreSQL aún arranca. Espera 5 segundos y repite |
| `The container name "/pg-prueba" is already in use` | `docker rm -f pg-prueba` y repite |

## Resultado

Has visto perder y conservar datos. Los `sleep 10` son una mala solución: esperan a ciegas. En la práctica 4 los sustituye un healthcheck.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 2: construir una imagen](02-construir-una-imagen.md) | [Práctica 4: todo junto con Compose →](04-compose.md) |
