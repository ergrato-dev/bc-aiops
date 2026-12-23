# Práctica 1: tu primer contenedor

**Objetivo:** crear, observar, detener y borrar contenedores con soltura.

**Necesitas:** Docker funcionando. **Tiempo:** 60 min. **Carpeta:** cualquiera; no se crean archivos.

## Paso 1. Comprobar Docker

```bash
docker version --format '{{.Server.Version}}'
```

Debe aparecer un número de versión. Si dice `permission denied`, revisa el grupo `docker` en la [preparación del entorno](../../../docs/setup-entorno.md#4-docker).

## Paso 2. Ejecutar una orden dentro de Ubuntu

```bash
docker run --rm ubuntu:noble-20261120.1 cat /etc/os-release | head -4
```

La primera vez descarga la imagen. Después muestra:

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
VERSION="24.04.5 LTS (Noble Numbat)"
```

| Parte | Significado |
|---|---|
| `docker run` | Crea un contenedor y lo arranca |
| `--rm` | Lo borra cuando termina |
| `ubuntu:noble-20261120.1` | La imagen |
| `cat /etc/os-release` | La orden que se ejecuta **dentro** |

El contenedor nació, ejecutó `cat` y desapareció.

## Paso 3. Mirar desde dentro

```bash
docker run --rm -it ubuntu:noble-20261120.1 bash
```

`-it` conecta tu teclado y tu pantalla con el contenedor. Cambia el texto del inicio de línea: estás dentro. Escribe estas órdenes una a una:

```bash
whoami
hostname
echo $$
ls /home
exit
```

- `whoami` responde `root`: por defecto, un contenedor se ejecuta como administrador. Lo corregirás en la práctica 2.
- `hostname` responde algo como `3252d010a5f6`, un nombre al azar.
- `echo $$` muestra el número de tu proceso: `1`. El contenedor cree que no hay nadie más.
- `ls /home` no muestra tus carpetas. Los archivos son los de la imagen.

## Paso 4. Un contenedor que sigue vivo

Este escribe la hora cada 5 segundos:

```bash
docker run -d --name reloj ubuntu:noble-20261120.1 sh -c 'while true; do date; sleep 5; done'
docker ps
```

`-d` lo deja en segundo plano y `--name` le pone nombre. En `docker ps`, la columna `STATUS` dice `Up` y los segundos que lleva.

Lee lo que escribe:

```bash
docker logs reloj
```

```text
Wed Dec 23 05:08:39 UTC 2026
Wed Dec 23 05:08:44 UTC 2026
```

Los contenedores usan UTC. Con `docker logs -f reloj` sigues la salida en directo; sal con `Ctrl+C`, que no detiene el contenedor.

Entra sin detenerlo:

```bash
docker exec reloj ls /
```

`exec` ejecuta una orden en un contenedor **que ya está en marcha**.

## Paso 5. Detenerlo y leer el código de salida

```bash
docker stop reloj
docker inspect reloj --format '{{.State.ExitCode}}'
```

Tarda unos 10 segundos y el código es `137`. ¿Por qué?

1. `docker stop` pide al proceso 1 que termine, con la señal `SIGTERM`.
2. `sh`, como proceso 1, no hace caso de esa señal.
3. A los 10 segundos Docker lo mata con `SIGKILL`, la señal número 9. El código es 128 + 9 = 137.

Un servicio bien hecho atiende `SIGTERM`: termina lo que tiene a medias y sale solo.

## Paso 6. Limpiar

`docker ps` ya no lo muestra, pero existe:

```bash
docker ps -a --filter name=reloj
docker rm reloj
```

`-a` incluye los detenidos. `docker rm` responde `reloj`: borrado.

## Si algo falla

| Mensaje | Qué hacer |
|---|---|
| `Conflict. The container name "/reloj" is already in use` | Ya existe uno con ese nombre: `docker rm -f reloj` y repite |
| `Cannot connect to the Docker daemon` | Docker está parado: `sudo systemctl start docker` |

## Resultado

Sabes crear, mirar, entrar, detener y borrar un contenedor, y explicar un código 137. No hay nada que guardar en Git.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Seguridad de contenedores](../1-teoria/05-seguridad-de-contenedores.md) | [Práctica 2: construir una imagen →](02-construir-una-imagen.md) |
