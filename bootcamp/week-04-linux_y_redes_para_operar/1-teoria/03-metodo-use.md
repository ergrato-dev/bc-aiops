# El método USE

Con prisa, se mira la gráfica conocida. Si no muestra nada, se reinicia. El método **USE**, de Brendan Gregg, cambia la intuición por una lista: para **cada recurso**, tres preguntas.

| Letra | Pregunta | Ejemplo con la CPU |
|:--:|---|---|
| **U**tilización | ¿Qué parte del recurso o del tiempo está ocupada? | 95 % ocupada |
| **S**aturación | ¿Hay trabajo esperando? | 12 procesos en cola |
| **E**rrores | ¿Cuántas operaciones fallan? | — |

**¿Para qué?** Para terminar. La lista es finita: recurso por recurso, o encuentras el saturado o lo descartas. También te dice qué **no** has mirado.

## Uso alto no es saturación

Una CPU al 100 % procesando un informe nocturno está bien aprovechada. El problema empieza cuando **otros esperan**.

Al revés también ocurre: el uso medio de un minuto puede ser del 40 % y esconder diez segundos al 100 % en los que todo se detuvo.

![Tres situaciones: uso bajo, uso alto sin espera y uso alto con cola](../0-assets/02-use.svg)

## PSI: la espera, medida

Linux mide la saturación directamente. **PSI** (*Pressure Stall Information*) dice qué porcentaje del tiempo hubo tareas detenidas por falta de un recurso. Hay un archivo por recurso: `/proc/pressure/cpu`, `memory` e `io`.

```text
some avg10=0.00 avg60=0.06 avg300=0.62 total=36741328
full avg10=0.00 avg60=0.04 avg300=0.46 total=28265386
```

| Parte | Significado |
|---|---|
| `some` | Al menos una tarea esperaba |
| `full` | Todas las tareas activas esperaban a la vez: nadie avanzaba |
| `avg10`, `avg60`, `avg300` | Porcentaje del tiempo en los últimos 10, 60 y 300 segundos |
| `total` | Microsegundos de espera acumulados |

La lectura de arriba es de memoria: ahora no hay espera, pero en los últimos cinco minutos sí hubo un poco. Comparar las tres ventanas dice si el problema empieza o termina.

PSI necesita un kernel que lo incluya. Si `/proc/pressure` no existe en tu equipo, tu recolector guardará esos campos vacíos y seguirá con el resto. Un dato que falta **no es un cero**: cero significa «no hubo espera».

## La lista de la semana

| Recurso | Utilización | Saturación | Errores |
|---|---|---|---|
| CPU | Diferencia de `/proc/stat` | PSI de CPU | — |
| Memoria | `MemAvailable` | PSI de memoria | `oom_kill` |
| Disco | `df -h`, `df -i` | PSI de disco | `No space left on device` |
| Procesos | `pids.current` | — | `pids.events` |
| Red | Bytes de `ip -s link` | Cola de `ss -lt` | Descartes de `ip -s link` |

Los nombres nuevos se explican en los dos documentos siguientes.

## Lo que USE no encuentra

USE mira **recursos**. No ve una consulta mal escrita, un permiso que falta ni un bloqueo en la base de datos. Si ningún recurso está saturado, el resultado también sirve: el problema está en el programa o en algo de lo que depende. En la semana 05 añadirás el método RED, que mira las **peticiones**.

## De la lista a la regla

Una regla como «memoria por encima del 90 % o PSI por encima de 10» ya es un detector. Es tosco: el mismo límite para todas las horas y todos los equipos. Aun así, será tu **línea base**. En la semana 13 compararás con ella detectores estadísticos, y solo merecerán la pena si la superan.

## Comprueba que lo entendiste

1. CPU al 98 % y PSI de CPU en 0. ¿Hay que actuar?
2. ¿Por qué no guardar un 0 cuando el kernel no ofrece PSI?
3. Repasaste todos los recursos y ninguno está saturado. ¿Perdiste el tiempo?

<details>
<summary>Respuestas</summary>

1. No por ahora. Está muy ocupada, pero nadie espera.
2. Porque 0 afirma que no hubo espera. Un campo vacío dice la verdad: no se midió.
3. No. Descartaste una familia entera de causas y sabes que toca mirar el programa y sus dependencias.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← CPU, memoria y disco](02-cpu-memoria-y-disco.md) | [DNS, TCP y HTTP →](04-dns-tcp-y-http.md) |
