# cgroups: el límite de cada contenedor

El equipo tiene la CPU al 20 % y tu servicio tarda diez veces más de lo normal. No es contradictorio: el servicio choca con **su** límite, no con el del equipo.

## Qué es un cgroup

Un **cgroup** (*control group*) es un grupo de procesos con límites y contadores propios. Docker crea uno por contenedor. Dentro de él, los contadores están en `/sys/fs/cgroup`.

Un contenedor es, en lo esencial, dos cosas: **namespaces**, que limitan lo que un proceso **ve**, y **cgroups**, que limitan lo que **gasta**.

| En Compose | Archivo | Qué pasa al alcanzarlo |
|---|---|---|
| `cpus` | `cpu.max` | El kernel lo pausa hasta el siguiente periodo |
| `mem_limit` | `memory.max` | Recupera caché; si no basta, mata un proceso |
| `pids_limit` | `pids.max` | No puede crear más procesos ni hilos |

**La CPU frena. La memoria mata.** Un límite de CPU corto da un servicio lento. Uno de memoria corto da reinicios.

## La CPU en periodos

`cpus: 0.5` se traduce en `50000 100000` dentro de `cpu.max`: en cada periodo de 100 000 microsegundos, el contenedor puede gastar 50 000. Cuando los agota, espera al periodo siguiente. Esa pausa se llama **throttling** y queda contada en `cpu.stat`:

| Contador | Significado |
|---|---|
| `nr_periods` | Periodos transcurridos con actividad |
| `nr_throttled` | En cuántos se le pausó |
| `throttled_usec` | Microsegundos en pausa |

## Dónde mirar

| Archivo | Pregunta que responde |
|---|---|
| `cpu.stat` | ¿Lo están pausando? |
| `memory.current`, `memory.max` | ¿Cuánto usa y cuánto puede usar? |
| `memory.events` | ¿El kernel ha matado procesos? Contador `oom_kill` |
| `pids.current`, `pids.events` | ¿Se quedó sin procesos? Contador `max` |
| `cpu.pressure`, `memory.pressure`, `io.pressure` | PSI, solo de este contenedor |

## El contenedor ve el equipo entero

Dentro de un contenedor, `/proc/stat` y `/proc/meminfo` muestran los datos **del equipo**, no los suyos. Esto tiene dos consecuencias:

- **Una trampa.** Un programa que reserva la mitad de la memoria que ve en `/proc/meminfo` puede superar su límite y morir.
- **Una ventaja.** Tu recolector puede medir el equipo desde un contenedor corriente, sin permisos especiales.

### La presión del equipo también se contagia

Medida real, en un equipo de ocho CPU, con un contenedor frenado por su límite y otros cuatro que apenas usan CPU:

```text
cpu_percent=13.1  cpu_pressure=42.34
```

El equipo tiene la CPU casi libre y su presión es alta. PSI cuenta tareas que quieren avanzar y no pueden, **también** cuando lo que las detiene es la cuota de su contenedor.

**¿Impacto?** Una regla que solo mira la presión del equipo dirá «falta CPU» y alguien comprará una máquina más grande que no arregla nada. Uso bajo con presión alta es la señal para mirar los contenedores uno por uno.

## Seguridad: un límite es una defensa

Sin límites, un solo contenedor puede dejar sin recursos a los demás, por error o por ataque. Un programa que se copia a sí mismo sin parar, una **fork bomb**, agota los procesos de todo el equipo en segundos. Con `pids_limit`, solo se perjudica a sí mismo.

Desde esta semana, todos tus contenedores llevan cuatro límites: CPU, memoria, procesos y tamaño de logs.

La segunda defensa es el propio recolector. Muchos agentes de monitoreo piden ejecutarse como administrador, ver todos los procesos o leer `/var/run/docker.sock`. Ese último archivo permite dar órdenes a Docker: quien controla el agente controla el equipo. **Una herramienta de observación comprometida es una puerta a todo lo que observa.**

Tu recolector no tendrá ninguno de esos accesos. Medirá menos cosas, y es una decisión: hoy no necesitas más.

## Comprueba que lo entendiste

1. El equipo está al 20 % de CPU y el servicio va lento. ¿Qué archivo miras?
2. ¿Qué diferencia hay entre agotar la CPU y agotar la memoria?
3. ¿Por qué el recolector no monta `/var/run/docker.sock`?

<details>
<summary>Respuestas</summary>

1. `cpu.stat` del contenedor. Si `nr_throttled` crece, lo está frenando su propio límite.
2. Sin CPU, el proceso espera. Sin memoria, el kernel lo mata.
3. Porque con ese archivo se controla Docker y, a través de él, el equipo entero. No lo necesita para leer `/proc`.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← DNS, TCP y HTTP](04-dns-tcp-y-http.md) | [Práctica 1. Procesos y señales →](../2-practicas/01-procesos-y-senales.md) |
