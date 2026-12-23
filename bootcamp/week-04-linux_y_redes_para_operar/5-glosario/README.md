# Glosario de la semana 04

| Término | Qué significa | Ejemplo |
|---|---|---|
| **carga media** | Procesos que querían avanzar, en promedio | 4 con 8 CPU: hay sitio |
| **cgroup** | Grupo de procesos con límites y contadores propios | Docker crea uno por contenedor |
| **código de salida** | Número que deja un proceso al terminar | `137` es 128 + `SIGKILL` |
| **DNS** | Sistema que convierte nombres en direcciones IP | `postgres` a `192.168.112.2` |
| **fork bomb** | Programa que se copia sin parar hasta agotar los procesos | `pids_limit` la contiene |
| **inodo** | Registro que el disco usa por cada archivo | `df -i` muestra cuántos quedan |
| **OOM killer** | Parte del kernel que mata procesos cuando falta memoria | Aumenta `oom_kill` |
| **PID** | Número que identifica un proceso | `/proc/1/status` |
| **proceso** | Programa en ejecución, con su memoria y su usuario | El servicio es el proceso 1 de su contenedor |
| **PSI** | Porcentaje del tiempo con tareas detenidas por falta de un recurso | `some avg10=43.24` |
| **saturación** | Trabajo que espera por un recurso | PSI de memoria en 40 |
| **señal** | Aviso que el kernel entrega a un proceso | `SIGTERM` pide terminar |
| **socket** | Extremo de una conexión de red | `ss -ltn` lista los que escuchan |
| **superficie de ataque** | Conjunto de puntos por los que alguien podría entrar | Un solo puerto publicado |
| **swap** | Disco usado como ampliación lenta de la memoria | `memswap_limit` la impide en `toolbox` |
| **throttling** | Pausa de un contenedor que agotó su tiempo de CPU | `nr_throttled` crece |
| **tick** | Unidad con la que el kernel cuenta el tiempo de CPU | Una centésima de segundo, normalmente |
| **TTL** | Tiempo durante el que se puede recordar una respuesta DNS | 600 segundos |
| **USE** | Método: utilización, saturación y errores de cada recurso | CPU al 95 % y 12 procesos en cola |

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Enlaces de la semana 04](../4-recursos/webgrafia/README.md) | [Rúbrica de la semana 04 →](../rubrica-evaluacion.md) |
