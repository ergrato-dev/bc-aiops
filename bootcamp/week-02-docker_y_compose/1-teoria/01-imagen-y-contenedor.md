# Imagen y contenedor

Tu programa de la semana 01 funciona en tu equipo porque tiene Python 3.14.10, tus archivos y una carpeta concreta. En otro equipo puede faltar algo. Un contenedor lleva todo eso consigo.

- **Imagen:** paquete de solo lectura con un sistema de archivos y la orden que se ejecuta al arrancar. Es la receta ya cocinada y congelada.
- **Contenedor:** un proceso en marcha creado desde una imagen, aislado del resto. De una imagen salen tantos contenedores como quieras.
- **Registro** (*registry*): el servidor de donde se descargan las imágenes. El de Docker se llama Docker Hub.

**¿Para qué?** Para que el programa se comporte igual en tu equipo, en el de tu compañero y en el servidor.

**¿Impacto?** En operaciones, volver a la versión de ayer es arrancar la imagen de ayer. Sin imágenes, hay que recordar qué se instaló y deshacerlo a mano.

## No es una máquina virtual

![Las máquinas virtuales llevan un kernel propio; los contenedores comparten el del equipo](../0-assets/01-maquina-virtual-y-contenedor.svg)

El **kernel** es la parte del sistema operativo que reparte la CPU, la memoria y el disco. Un contenedor no lleva uno: usa el de tu equipo. Por eso arranca en menos de un segundo.

Cuando decimos «contenedor de Ubuntu 24.04» hablamos de los archivos y programas de Ubuntu, no de su kernel.

> [!WARNING]
> Compartir el kernel tiene un precio de seguridad: un contenedor aísla menos que una máquina virtual. Un fallo del kernel, o un contenedor con demasiados permisos, puede dar acceso al equipo entero. La [teoría 5](05-seguridad-de-contenedores.md) trata cómo reducir ese riesgo.

## Cómo aísla Linux

| Mecanismo | Qué limita | Ejemplo |
|---|---|---|
| **Namespaces** | Lo que el proceso **ve** | Cree que es el proceso número 1 y que está solo |
| **Cgroups** | Lo que el proceso **gasta** | No puede pasar de 256 MB de memoria |
| **Capabilities** | Lo que el proceso **puede hacer** | No puede cambiar la configuración de red |

## El nombre de una imagen

`ghcr.io/astral-sh/uv:0.13.14` tiene tres partes:

| Parte | Valor | Si falta |
|---|---|---|
| Registro | `ghcr.io` | Docker Hub |
| Repositorio | `astral-sh/uv` | Es obligatorio |
| Etiqueta | `0.13.14` | Docker usa `latest` |

`latest` no significa «probada» ni «segura». Es una etiqueta que cambia de contenido: hoy descargas una imagen y mañana otra. En este bootcamp cada imagen lleva una versión exacta.

## La vida de un contenedor

Un contenedor vive lo que vive su proceso principal. Si el programa termina, el contenedor se detiene, aunque haya acabado bien.

El **código de salida** dice cómo terminó:

| Código | Significado |
|:--:|---|
| 0 | Terminó bien |
| 1 | El programa falló |
| 137 | Lo mataron a la fuerza: por ejemplo, superó la memoria permitida o no atendió la orden de parar |

Lo que un contenedor escribe dentro de sí desaparece al borrarlo. Para conservar datos hacen falta volúmenes, que llegan en la [teoría 3](03-redes-volumenes-y-secretos.md).

## Comprueba que lo entendiste

1. ¿Qué diferencia hay entre una imagen y un contenedor?
2. Un contenedor aparece como detenido con código 0. ¿Es un fallo?
3. ¿Por qué un contenedor aísla menos que una máquina virtual?

<details>
<summary>Respuestas</summary>

1. La imagen es el paquete congelado; el contenedor es un proceso en marcha creado a partir de ella.
2. No. Su programa terminó bien. Es lo normal en una tarea que hace su trabajo y acaba.
3. Porque comparte el kernel con el equipo y con los demás contenedores.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Semana 02 — Docker y Compose](../README.md) | [Dockerfile y capas →](02-dockerfile-y-capas.md) |
