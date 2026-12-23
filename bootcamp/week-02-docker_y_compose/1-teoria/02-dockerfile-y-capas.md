# Dockerfile y capas

Un **Dockerfile** es un archivo de texto con las órdenes para construir una imagen. Se guarda en Git junto al código.

**¿Para qué?** Para que la construcción sea repetible y se pueda revisar.

**¿Impacto?** Si alguien instala algo a mano dentro de un contenedor, se pierde al borrarlo y nadie sabe que existió.

## Las instrucciones que usarás

| Instrucción | Qué hace |
|---|---|
| `FROM` | Elige la imagen de partida |
| `RUN` | Ejecuta una orden **al construir** |
| `COPY` | Copia archivos de tu carpeta a la imagen |
| `COPY --from` | Copia archivos desde otra imagen |
| `WORKDIR` | Fija la carpeta de trabajo y la crea si falta |
| `ENV` | Define una variable de entorno |
| `USER` | Cambia el usuario para lo que viene después |
| `CMD` | Indica qué se ejecuta **al arrancar** el contenedor |

La confusión más común es `RUN` con `CMD`. `RUN` prepara la cocina una vez; `CMD` es el plato que sale cada vez que arrancas.

## Capas y caché

Las instrucciones que cambian archivos crean una **capa**. Docker guarda cada una y la reutiliza si ni la instrucción ni los archivos que copia han cambiado.

![Al cambiar un archivo Python solo se rehace la última capa](../0-assets/02-capas-y-cache.svg)

De aquí sale la regla de orden: **primero lo que cambia poco, al final lo que cambia mucho**. Las dependencias cambian una vez al mes; tu código, veinte veces al día. Si copiaras el código antes de instalar, cada cambio volvería a descargar las dependencias.

## Las capas no olvidan

Borrar un archivo en una capa no lo quita de la anterior. Este Dockerfile **filtra** el secreto, aunque parezca que lo borra:

```dockerfile
# MAL: no lo copies
ARG TOKEN
RUN echo "$TOKEN" > /token && rm /token
```

Cualquiera que tenga la imagen puede leer su historia:

```text
$ docker history --no-trunc --format '{{.CreatedBy}}' fuga:prueba
RUN |1 TOKEN=clave-de-mentira /bin/sh -c echo "$TOKEN" > /token && rm /token # buildkit
```

> [!IMPORTANT]
> Un secreto que entró en una imagen está comprometido. No basta con construir otra: hay que **cambiar el secreto**.

## El contexto y `.dockerignore`

Al construir, Docker toma los archivos de tu carpeta: el **contexto**. `.dockerignore` dice qué dejar fuera. Sirve para dos cosas:

- **Seguridad:** `.env` y `.git` no pueden acabar en la imagen por un `COPY` descuidado.
- **Velocidad:** `.venv` y los datos no se envían en cada construcción.

Copiar por lista (`COPY *.py ./`) es más seguro que copiarlo todo (`COPY . .`): un archivo nuevo no entra sin que lo decidas.

## Por qué Ubuntu 24.04 con fecha

La etiqueta `ubuntu:24.04` recibe parches y cambia. `ubuntu:noble-20261120.1` es siempre la misma imagen (*noble* es el nombre de la versión 24.04).

Fijar la fecha tiene un coste: también fija sus vulnerabilidades. Lo resolverás en la [práctica 5](../2-practicas/05-seguridad-y-diagnostico.md) aplicando los parches al construir y analizando el resultado.

## Comprueba que lo entendiste

1. ¿Por qué se copia `uv.lock` antes que los archivos `.py`?
2. Una compañera puso una clave con `ENV` y la quitó en la línea siguiente. ¿Está a salvo?
3. ¿Cuándo se ejecuta `RUN` y cuándo `CMD`?

<details>
<summary>Respuestas</summary>

1. Porque cambia menos. Así, al tocar el código, la capa con las dependencias se reutiliza.
2. No. Sigue en la historia de la imagen. Hay que cambiar la clave.
3. `RUN` al construir la imagen; `CMD` cada vez que arranca un contenedor.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Imagen y contenedor](01-imagen-y-contenedor.md) | [Redes, volúmenes y secretos →](03-redes-volumenes-y-secretos.md) |
