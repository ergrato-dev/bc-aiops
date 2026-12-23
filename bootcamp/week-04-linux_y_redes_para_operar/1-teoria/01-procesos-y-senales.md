# Procesos y señales

Tu servicio «está caído». Antes de reiniciarlo conviene saber qué significa: ¿el proceso terminó, está esperando o está vivo y no avanza? Reiniciar sin mirar borra las pruebas.

## Qué es un proceso

Un **programa** es un archivo. Un **proceso** es ese programa en ejecución, con su memoria, sus archivos abiertos y su usuario. Linux le asigna un número, el **PID**, y recuerda qué proceso lo creó, el **PPID**.

Linux muestra cada proceso como una carpeta: `/proc/PID/`. No son archivos en disco; el kernel escribe su contenido en el momento en que los lees.

| Archivo | Qué contiene |
|---|---|
| `/proc/PID/status` | Estado, usuario, memoria y permisos |
| `/proc/PID/cmdline` | La orden completa con la que se inició |
| `/proc/PID/environ` | Sus variables de entorno |
| `/proc/PID/fd/` | Los archivos y conexiones que tiene abiertos |

**¿Para qué?** `ps`, `top` y casi todo agente de monitoreo leen de ahí. El recolector que escribirás esta semana, también.

## Estados

| Letra | Estado | Qué te dice |
|:--:|---|---|
| `R` | Ejecutándose o en cola para la CPU | Muchos a la vez: puede faltar CPU |
| `S` | Dormido, esperando algo | Lo normal en un servicio sin peticiones |
| `D` | Esperando al disco u otro dispositivo; no se puede interrumpir | Varios a la vez: mira el disco |
| `T` | Detenido | Alguien lo pausó |
| `Z` | Zombi: terminó y su padre no recogió el resultado | Uno no molesta. Miles agotan los PID |

## Señales

Una **señal** es un aviso que el kernel entrega a un proceso.

| Señal | Número | Se puede atender | Uso |
|---|:--:|:--:|---|
| `SIGINT` | 2 | Sí | Ctrl + C |
| `SIGTERM` | 15 | Sí | «Termina en orden» |
| `SIGKILL` | 9 | No | El kernel lo elimina sin avisarle |

`docker stop` envía `SIGTERM`, espera 10 segundos y, si el proceso sigue vivo, envía `SIGKILL`.

![Qué ocurre al detener un contenedor, según el proceso atienda SIGTERM o no](../0-assets/01-signals.svg)

**¿Impacto?** Un proceso que no atiende `SIGTERM` hace lento cada despliegue y pierde el trabajo que tenía a medias. Hay una trampa: el proceso con PID 1 de un contenedor **ignora** `SIGTERM` si no ha declarado qué hacer con ella. El mismo programa que fuera de Docker termina al instante, dentro tarda 10 segundos.

## Códigos de salida

Al terminar, un proceso deja un número. `0` es éxito. Si lo mató una señal, Docker y la shell muestran **128 más el número de la señal**:

| Código | Significado |
|:--:|---|
| `0` | Terminó bien |
| `1` | Error del programa. Mira sus logs |
| `137` | 128 + 9: `SIGKILL`. Alguien lo forzó o se quedó sin memoria |
| `143` | 128 + 15: `SIGTERM`. Se le pidió terminar |

El código es una pista, no un veredicto. `137` aparece igual cuando agotas la espera de `docker stop` y cuando el kernel mata por memoria. En la práctica 3 aprenderás a distinguirlos.

## Seguridad: la línea de comandos es pública

Cualquier usuario de la misma máquina puede leer `/proc/PID/cmdline`. Si escribes `programa --password abc`, la contraseña queda a la vista de todos mientras el proceso viva, y también en el historial de la shell.

Las variables de entorno están algo más protegidas: solo las leen el mismo usuario y el administrador. Pero las heredan los procesos hijos y aparecen en `docker inspect`. Por eso, desde la semana 03, las contraseñas llegan en archivos.

Hay una consecuencia para AIOps: un recolector que guarda la línea de comandos de cada proceso puede llevarse contraseñas a la base de datos. El tuyo no las guardará.

## Comprueba que lo entendiste

1. Un contenedor tarda siempre 10 segundos en detenerse. ¿Qué sospechas?
2. Un proceso terminó con código `137`. ¿Puedes afirmar que se quedó sin memoria?
3. ¿Por qué no pasar una contraseña como argumento?

<details>
<summary>Respuestas</summary>

1. No atiende `SIGTERM`: Docker espera y acaba enviando `SIGKILL`.
2. No. Solo sabes que recibió `SIGKILL`. Hace falta otra prueba, como el contador `oom_kill` del contenedor.
3. Porque cualquier usuario de la máquina la lee en `/proc/PID/cmdline` con `ps`.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Semana 04 — Linux y redes para operar](../README.md) | [CPU, memoria y disco →](02-cpu-memoria-y-disco.md) |
