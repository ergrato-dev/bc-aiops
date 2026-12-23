# CPU, memoria y disco

«El servidor va lento» no es un diagnóstico. Lento por qué: ¿los procesos esperan CPU, memoria o disco? Cada recurso deja huellas distintas, y casi todas se leen en `/proc`.

## CPU: una diferencia, no una foto

`/proc/stat` cuenta en qué ha gastado el tiempo la CPU desde que arrancó el equipo. La unidad es el **tick**, normalmente una centésima de segundo. Dos lecturas reales, con un segundo de diferencia:

```text
     user    nice system idle    iowait irq softirq steal guest guest_nice
cpu  1304202 65   143715 4630271 81409  0   95809   0     0     0
cpu  1304254 65   143792 4630938 81409  0   95826   0     0     0
```

(La primera línea no está en el archivo: la añadimos para nombrar las columnas.)

1. Resta cada columna: `user` 52, `system` 77, `idle` 667, `softirq` 17. Las demás no cambian.
2. Suma todo: 52 + 77 + 667 + 17 = **813** ticks. El equipo tiene 8 CPU, y cada una aporta unos 100.
3. Quita el tiempo sin trabajo, que es `idle` más `iowait`: 813 − 667 = **146** ticks ocupados.
4. Uso de CPU: 146 / 813 = **18 %**.

**¿Impacto?** Con una sola lectura obtendrías el promedio desde el arranque, que puede ser de hace semanas. Una saturación de ahora mismo no se notaría.

> [!NOTE]
> `iowait` es tiempo **sin trabajo** mientras se espera al disco. Contarlo como CPU ocupada es un error frecuente. `guest` tampoco se suma: ya está incluido en `user`.

### La carga media

`/proc/loadavg` empieza con tres números: cuántos procesos querían avanzar, en promedio, durante 1, 5 y 15 minutos. Incluye los que se ejecutan, los que esperan CPU y los que esperan disco (estado `D`).

Un 4 significa cosas distintas según el equipo: con 8 CPU sobra sitio; con 2 hay cola. Y como mezcla CPU y disco, dice que algo espera, pero no qué.

## Memoria: «libre» engaña

Extracto real de `/proc/meminfo`:

```text
MemTotal:       16377464 kB
MemFree:         6217016 kB
MemAvailable:   10954052 kB
Cached:          3910052 kB
```

Linux usa la memoria sobrante para guardar copias de archivos leídos, la **caché de páginas**. Si un programa necesita ese espacio, el kernel se lo cede. Por eso hay dos cifras:

| Campo | Qué cuenta |
|---|---|
| `MemFree` | Lo que nadie usa, ni siquiera como caché |
| `MemAvailable` | Lo que un programa nuevo podría obtener sin recurrir a swap (estimación del kernel) |

Con `MemFree` parecería ocupado el 62 %. Con `MemAvailable`, el **33 %**. La segunda es la que importa: una alerta sobre memoria libre saltaría en equipos sanos.

Cuando de verdad no queda, el kernel elige un proceso y lo mata con `SIGKILL`. Es el **OOM killer** (*out of memory*).

## Disco: tres formas de agotarse

| Qué se agota | Síntoma | Dónde se ve |
|---|---|---|
| Espacio | `No space left on device` | `df -h` |
| Inodos: uno por archivo | El mismo error, aunque sobre espacio | `df -i` |
| Velocidad | Procesos en estado `D`, esperas largas | `/proc/pressure/io` |

**El archivo fantasma.** `df` pregunta al sistema de archivos cuánto hay ocupado. `du` recorre las carpetas y suma lo que ve. Si borras un archivo que un proceso tiene abierto, desaparece de la carpeta, pero el espacio no se libera hasta que el proceso lo cierre. `df` dirá lleno y `du`, casi vacío.

Es el final habitual de «borré el log enorme y el disco sigue lleno». El espacio vuelve al cerrar o reiniciar el proceso que lo tenía abierto.

## Seguridad: llenar también es atacar

Quien no puede entrar a tu sistema todavía puede agotarlo. Un registro que escribe una línea por cada petición convierte un aluvión de peticiones en un disco lleno, y PostgreSQL deja de aceptar escrituras cuando se queda sin espacio.

Docker guarda por defecto los logs de cada contenedor **sin límite de tamaño**. Esta semana les pondrás uno.

## Comprueba que lo entendiste

1. ¿Por qué hacen falta dos lecturas de `/proc/stat`?
2. `MemFree` está casi en cero y `MemAvailable` en la mitad del total. ¿Hay problema?
3. `df` marca 100 % y `du` suma 2 MiB. ¿Qué buscas?

<details>
<summary>Respuestas</summary>

1. Porque son contadores acumulados desde el arranque. La diferencia es lo ocurrido en el intervalo.
2. No. La memoria está usada como caché y el kernel la cede cuando hace falta.
3. Un archivo borrado que un proceso mantiene abierto. En `/proc/PID/fd` aparece con la marca `(deleted)`.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Procesos y señales](01-procesos-y-senales.md) | [El método USE →](03-metodo-use.md) |
