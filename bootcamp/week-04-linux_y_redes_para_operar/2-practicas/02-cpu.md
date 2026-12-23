# Práctica 2. CPU: uso, espera y freno

**Objetivo:** distinguir una CPU ocupada de una CPU saturada, y encontrar un servicio lento por su propio límite.
**Necesitas:** la práctica 1 terminada y `toolbox` encendido.
**Tiempo:** 75 min.
**Carpeta:** `~/aiops-biblioteca`.

## Paso 1. Un programa que solo gasta CPU

Crea `lab/burn.py`:

```python
"""Ocupa CPU: burn.py PROCESOS SEGUNDOS."""

import multiprocessing
import sys
import time


def burn(seconds):
    end = time.monotonic() + seconds
    turns = 0
    while time.monotonic() < end:
        sum(range(10_000))
        turns += 1
    # Una sola escritura: así no se mezclan las líneas de varios procesos.
    sys.stdout.write(f"vueltas={turns}\n")


if __name__ == "__main__":
    workers, seconds = int(sys.argv[1]), float(sys.argv[2])
    for _ in range(workers):
        multiprocessing.Process(target=burn, args=(seconds,)).start()
```

Recibe cuántos procesos abre y durante cuántos segundos. Cada proceso cuenta las vueltas que consigue dar: es el trabajo útil.

## Paso 2. Cuatro procesos no dan cuatro veces más

El contenedor tiene `cpus: 1`. Prueba con uno y luego con cuatro procesos, diez segundos cada vez:

```bash
docker compose run --rm toolbox python3 burn.py 1 10
docker compose run --rm toolbox python3 burn.py 4 10
```

```text
vueltas=67891
vueltas=16391
vueltas=15566
vueltas=15398
vueltas=14981
```

La primera línea es la prueba con un proceso; las otras cuatro, la de cuatro. Suma las cuatro: 62 336 vueltas, algo **menos** que uno solo. Con cuatro procesos no hay más trabajo hecho, solo más espera.

## Paso 3. Encuentra el freno

Inicia una prueba larga en segundo plano y, a los diez segundos, mira sus contadores:

```bash
docker compose run -d --name burner toolbox python3 burn.py 4 60
sleep 10
docker exec burner cat /sys/fs/cgroup/cpu.max
docker exec burner grep -E "nr_periods|nr_throttled|throttled_usec" /sys/fs/cgroup/cpu.stat
docker exec burner cat /sys/fs/cgroup/cpu.pressure
```

```text
100000 100000
nr_periods 130
nr_throttled 128
throttled_usec 43027315
some avg10=43.24 avg60=11.98 avg300=2.70 total=8401058
full avg10=43.24 avg60=11.98 avg300=2.70 total=8397958
```

| Dato | Lectura |
|---|---|
| `cpu.max` | Puede gastar 100 000 de cada 100 000 microsegundos: una CPU |
| `nr_throttled` 128 de 130 | Lo pausaron en casi todos los periodos |
| `avg10` 43 | El 43 % de los últimos 10 segundos hubo procesos esperando |

> [!NOTE]
> `throttled_usec` suma las pausas en cada CPU. Por eso marca 43 segundos cuando solo han pasado 13.

## Paso 4. Las dos vistas de la misma máquina

Repite rápido, antes de que termine el minuto:

```bash
docker stats --no-stream --format "{{.Name}} {{.CPUPerc}}" burner
docker exec burner top -bn1 | head -3
```

```text
burner 99.27%
top - 06:23:41 up  2:15,  0 user,  load average: 3.87, 5.33, 5.21
Tasks:   6 total,   5 running,   1 sleeping,   0 stopped,   0 zombie
%Cpu(s): 65.9 us,  0.0 sy,  0.0 ni, 32.9 id,  0.0 wa,  0.0 hi,  1.2 si,  0.0 st 
```

- `docker stats` mide **el contenedor**: usa toda la CPU que tiene permitida.
- La línea `%Cpu(s)` de `top` mide **el equipo entero**, aunque lo ejecutes dentro del contenedor. Tus cifras dependerán de lo que tengas abierto.

El contenedor está ahogado y al equipo le queda un tercio de la CPU libre. Quien solo mire el uso del equipo dirá que todo va bien.

Borra el contenedor:

```bash
docker rm -f burner
```

## Paso 5. El servicio lento que parece sano

Mide tu servicio tres veces:

```bash
for i in 1 2 3; do curl -s -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:8000/ready; done
```

```text
200 0.003257
200 0.002331
200 0.002532
```

Entre dos y tres milésimas de segundo. Baja ahora su límite a dos centésimas de CPU, sin reiniciarlo, y vuelve a medir:

```bash
docker update --cpus 0.02 $(docker compose ps -q service)
for i in 1 2 3 4 5; do curl -s -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:8000/ready; done
```

`docker compose ps -q service` devuelve el identificador del contenedor, y `$( )` lo coloca en la orden.

```text
200 0.103055
200 0.192804
200 0.093516
200 0.193939
200 0.093800
```

Es entre 30 y 80 veces más lento. Sin embargo, todo responde `200` y Docker lo sigue marcando `healthy`. Una comprobación de salud dice que funciona, **no** que funciona bien. Confirma la causa:

```bash
docker compose exec service grep -E "nr_periods|nr_throttled" /sys/fs/cgroup/cpu.stat
```

```text
nr_periods 766
nr_throttled 117
```

Ejecuta la orden dos veces con unos segundos entre ambas: lo que importa es que `nr_throttled` **crezca**.

Devuelve el límite normal:

```bash
docker update --cpus 1 $(docker compose ps -q service)
```

## Paso 6. Escribe el diagnóstico

Un diagnóstico útil tiene cuatro partes. Este es el del paso 5:

> **Síntoma:** `/ready` pasa de 3 a 100-200 milésimas.
> **Descartado:** el equipo tiene CPU libre.
> **Causa:** el contenedor choca con su límite de CPU.
> **Prueba:** `nr_throttled` crece mientras dura la lentitud, y al subir el límite vuelve a 3 milésimas.

La última línea distingue una causa de una coincidencia: al quitarla, el síntoma desaparece.

## Si algo falla

| Síntoma | Causa y solución |
|---|---|
| `container burner is not running` | Pasó el minuto. Bórralo con `docker rm burner` y repite el paso 3 |
| No existe `cpu.pressure` | Tu kernel no incluye PSI. Usa `nr_throttled`, que responde a la misma pregunta |
| El servicio sigue lento al final | Repite la última orden del paso 5 |

## Resultado

Sabes leer el freno de un contenedor y por qué «CPU del equipo al 60 %» no descarta nada.

```bash
git add lab
git commit -m "Añade la prueba de CPU"
```

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 1. Procesos y señales](01-procesos-y-senales.md) | [Práctica 3. Memoria y disco →](03-memoria-y-disco.md) |
