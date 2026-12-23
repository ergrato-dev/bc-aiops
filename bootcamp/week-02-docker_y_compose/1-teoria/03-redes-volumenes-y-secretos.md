# Redes, volúmenes y secretos

Un contenedor recién creado está aislado y olvida todo al borrarse. Aquí ves cómo hablar con él, cómo conservar sus datos y cómo darle una contraseña.

## Redes

Los contenedores de una misma red de Compose se encuentran **por el nombre de su servicio**. `centinela` se conecta a `postgres:5432` sin saber su dirección. Docker traduce el nombre con un DNS propio.

Dentro de un contenedor, `localhost` es **ese mismo contenedor**, no tu equipo ni sus vecinos. Es el error de conexión más frecuente.

### Publicar un puerto

Publicar un puerto permite entrar desde fuera de la red de Docker:

| Opción | Quién puede entrar |
|---|---|
| Sin `-p` | Solo los contenedores de su red |
| `-p 127.0.0.1:8000:8000` | Además, los programas de tu equipo |
| `-p 8000:8000` | Además, **cualquiera que alcance tu equipo por la red** |

El orden es `dirección:puerto del equipo:puerto del contenedor`.

> [!WARNING]
> En Linux, Docker escribe sus propias reglas de red, y un puerto publicado puede quedar abierto aunque el cortafuegos `ufw` parezca bloquearlo. Una base de datos publicada sin `127.0.0.1` en un servidor con IP pública la encuentran los escáneres automáticos. En este bootcamp ningún puerto se publica sin `127.0.0.1`.

### Red interna

Una red marcada como `internal` no tiene salida a internet. ¿Para qué? Si alguien toma el control de un contenedor, su siguiente paso suele ser descargar herramientas o enviar datos fuera. Sin salida, no puede hacerlo directamente.

## Volúmenes y montajes

| | Volumen | Montaje de carpeta |
|---|---|---|
| Ejemplo | `postgres-data:/var/lib/postgresql` | `./data:/app/data:ro` |
| Quién decide el lugar | Docker | Tú |
| Úsalo para | Datos que crea un servicio | Archivos tuyos que el contenedor lee |

`:ro` significa *read-only*: el contenedor puede leer, pero no modificar. Sin `:ro`, un error dentro del contenedor puede borrar archivos de tu equipo.

Monta lo mínimo. Un archivo mejor que una carpeta, y una carpeta mejor que tu directorio personal.

> [!CAUTION]
> Nunca montes `/var/run/docker.sock` en un contenedor que no controles por completo. Ese archivo es la puerta de control de Docker: quien lo usa puede crear contenedores con acceso a todo tu equipo. Por la misma razón, pertenecer al grupo `docker` equivale a ser administrador.

## Secretos

Una contraseña no va en el código, ni en el Dockerfile, ni en `compose.yaml`. Los tres se guardan en Git, y Git conserva la historia aunque borres la línea.

Esta semana usas un archivo `.env` con tres cuidados:

1. Está en `.gitignore` y en `.dockerignore`.
2. Solo tú puedes leerlo: `chmod 600 .env`.
3. La contraseña se genera al azar, no se inventa: `openssl rand -hex 24`.

Compose lee `.env` y sustituye `${POSTGRES_PASSWORD}`. En Git se guarda `.env.example`, con los nombres y sin los valores.

**Límite de esta solución:** la contraseña llega al contenedor como variable de entorno, y cualquiera que pueda usar Docker en ese equipo la ve con `docker inspect`. En tu portátil es aceptable; en un servidor compartido, no.

## Comprueba que lo entendiste

1. `centinela` intenta conectarse a `localhost:5432` y falla, pero PostgreSQL está sano. ¿Por qué?
2. ¿Necesita PostgreSQL publicar su puerto para que `centinela` lo use?
3. Subiste `.env` a Git y lo borraste en el commit siguiente. ¿Qué haces?

<details>
<summary>Respuestas</summary>

1. Porque `localhost` es el propio contenedor de `centinela`. Debe usar `postgres:5432`.
2. No. Están en la misma red. Publicarlo solo ampliaría quién puede atacarlo.
3. Cambiar la contraseña. Sigue en la historia y hay que darla por conocida.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Dockerfile y capas](02-dockerfile-y-capas.md) | [Compose, salud y límites →](04-compose-y-salud.md) |
