# Proyecto. Cinco fallos ocultos y un recolector

**Objetivo:** que `centinela` mida el equipo cada 15 segundos y que tú diagnostiques cinco fallos sin saber de antemano cuáles son.
**Necesitas:** el proyecto de la semana 03 terminado y las cinco prácticas de esta.
**Tiempo:** 4 h.
**Carpeta:** la de tu dominio. Los ejemplos usan `~/aiops-gimnasio`; cambia `gimnasio` por el tuyo.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Punto de partida

| Archivo | Qué haces con él |
|---|---|
| `tests/test_host.py` | Contrato de `host.py`. **No lo cambies** |
| `faults/run.py` | Los fallos. **No lo leas** hasta terminar el paso 5 |
| `informe-04.md` | Plantilla del informe |

Cópialos, junto con la caja de herramientas de la práctica 1:

```bash
cd ~/aiops-gimnasio
cp -r ~/bc-aiops/bootcamp/week-04-linux_y_redes_para_operar/3-proyecto/starter/. .
cp -r ~/aiops-biblioteca/toolbox .
ls
```

## Paso 1. Límites para todos

Repite en tu `compose.yaml` el paso 1 de la práctica 1: CPU, memoria, procesos y logs en `x-hardened` y en `postgres`.

Añade también el servicio que ejecuta los fallos, antes de la línea `networks:` que empieza sin sangría:

```yaml
  # Fallos provocados: gastan sus propios límites, no los del equipo.
  fault:
    <<: *hardened
    profiles: [lab]
    build: ./toolbox
    entrypoint: ["python3", "/faults/run.py"]
    memswap_limit: 256m
    tmpfs: ["/work:size=32m,uid=10002"]
    volumes:
      - ./faults:/faults:ro
      - ./dominio.json:/dominio.json:ro
    network_mode: none
```

`network_mode: none` lo deja sin red: un programa que falla a propósito no tiene por qué hablar con nadie.

## Paso 2. Los cálculos

Prepara pytest como en la práctica 5: `uv add --dev pytest==9.1.1`, las líneas de `[tool.pytest.ini_options]` y `--no-dev` en el `Dockerfile`.

Escribe `host.py` con estas funciones. Reciben texto y no abren archivos:

| Función | Recibe | Devuelve |
|---|---|---|
| `cpu_percent(before, after)` | Dos lecturas de `/proc/stat` | De 0 a 100, con un decimal |
| `memory_percent(meminfo)` | `/proc/meminfo` | De 0 a 100, con un decimal |
| `pressure(text)` | Un archivo de `/proc/pressure` | `avg10` de la línea `some`, o `None` si el texto está vacío |
| `saturated(sample)` | Un diccionario con las seis medidas | Lista con `cpu`, `memory` y `disk`, en ese orden, solo los saturados |

`saturated` compara cada recurso con dos límites: uno de uso y otro de presión. Empieza con 90 % de uso para los tres, y con presión de 20 para CPU, 10 para memoria y 20 para disco. Basta con que pase uno.

Ejecuta el contrato a menudo. Te dirá qué falta:

```bash
uv run pytest -q
```

El cálculo de CPU está resuelto a mano en la [teoría 2](../1-teoria/02-cpu-memoria-y-disco.md). Usa solo las ocho primeras columnas.

## Paso 3. El recolector

Escribe `collect_host.py`. Tiene que:

1. Leer `/proc/stat` una vez **antes** del bucle: la primera muestra necesita con qué comparar.
2. Esperar 15 segundos con `threading.Event`, como en la práctica 5. Acepta otro valor con `--interval`.
3. Reunir `cpu_percent`, `memory_percent`, `disk_percent`, `cpu_pressure`, `memory_pressure` e `io_pressure`.
4. Con `--dry-run`, mostrar la muestra. Sin esa opción, además, guardarla.
5. Al recibir `SIGTERM` o `SIGINT` (Ctrl + C), salir con código `0`.

Para el disco usa la biblioteca estándar:

```python
disk = os.statvfs("/")
usable = disk.f_blocks - disk.f_bfree + disk.f_bavail
disk_percent = round(100 * (1 - disk.f_bavail / usable), 1)
```

`statvfs` pregunta al sistema de archivos. `f_bavail` son los bloques que puede usar un usuario corriente, y `usable` descuenta los que el sistema reserva para `root`. Es la misma cuenta que hace `df`.

Si no existe `/proc/pressure/cpu`, guarda `None` y continúa. Si no existe `/proc/stat`, deja que falle: sin ese dato no hay recolector.

Pruébalo en tu equipo sin base de datos y detenlo con Ctrl + C:

```bash
uv run python collect_host.py --interval 2 --dry-run
```

```text
{"cpu_percent": 14.2, "memory_percent": 65.1, "disk_percent": 42.4, "cpu_pressure": 38.84, "memory_pressure": 0.05, "io_pressure": 0.09, "saturated": ["cpu"]}
cerrado en orden
```
Esta muestra se tomó durante uno de los fallos del paso 5. En reposo, `saturated` debe salir vacía: `[]`.

## Paso 4. Guarda las muestras

En `schema.sql`, crea `host_samples` con:

- `id`, generado por PostgreSQL, y `observed_at`, de tipo `timestamptz` y con `now()` por defecto;
- las tres columnas de porcentaje, obligatorias y con `CHECK` entre 0 y 100;
- las tres de presión, que **admiten nulo**, con el mismo `CHECK`;
- `COMMENT ON` en la tabla y en cada columna, con su unidad.

En `db/roles.sql`, da a `centinela_app` solo lo que necesita:

```sql
GRANT SELECT, INSERT ON host_samples TO centinela_app;
```

**¿Para qué sin `UPDATE` ni `DELETE`?** Las medidas son pruebas. Si alguien toma el recolector, puede añadir datos falsos, pero no borrar los que delatan su entrada.

Añade a `store.py` la función que inserta una muestra, con parámetros y nunca con texto unido. Y a `compose.yaml`, el servicio `host-collector`:

- parte de `x-hardened` y de la misma imagen que `centinela`, con la orden `["/app/.venv/bin/python", "collect_host.py"]`;
- recibe `PGHOST`, `PGDATABASE`, `PGUSER` y el secreto igual que `centinela`;
- usa solo la red `backend` y espera a `db-roles`;
- lleva `restart: unless-stopped`, para volver solo si PostgreSQL se cae un momento;
- **no** lleva `profiles`, volúmenes, puertos, `pid: host` ni `privileged`.

```bash
docker compose up -d --build --wait
sleep 35
docker compose exec postgres psql -U centinela -d centinela -c "SELECT observed_at, cpu_percent, memory_percent, cpu_pressure FROM host_samples ORDER BY id DESC LIMIT 2"
```

```text
          observed_at          | cpu_percent | memory_percent | cpu_pressure 
-------------------------------+-------------+----------------+--------------
 2026-12-23 06:42:34.982806+00 |         1.7 |           63.1 |         0.02
 2026-12-23 06:42:17.039242+00 |         3.3 |           63.1 |         0.18
(2 rows)
```

## Paso 5. Los cinco fallos

Cada fallo es un trabajo que se repite y agota **un** recurso de su contenedor. La letra que corresponde a cada recurso depende de tu dominio, así que la respuesta de otra persona no te sirve. Los recursos posibles son `cpu`, `memoria`, `disco`, `procesos` y `red`, uno por letra.

Inicia el primero y mira qué cuenta:

```bash
docker compose run -d --name fault-a fault A
sleep 15
docker logs fault-a
```

Lo que verás depende de tu letra. Dos ejemplos reales:

```text
vuelta 4: fallida en 3.0 s
vuelta 5: completada en 2.1 s
```

El trabajo no dice por qué falla, como ocurre a menudo de verdad. Búscalo con el método USE. No te pares en el primer indicio: anota los cinco recursos.

| Recurso | Orden, desde tu terminal | Señal de saturación |
|---|---|---|
| CPU | `docker exec fault-a cat /sys/fs/cgroup/cpu.stat` | `nr_throttled` crece deprisa |
| Memoria | `docker exec fault-a cat /sys/fs/cgroup/memory.events` | `oom_kill` crece |
| Disco | `docker exec fault-a df -h /work` | 100 % |
| Procesos | `docker exec fault-a cat /sys/fs/cgroup/pids.events` | `max` crece |
| Red | `docker exec fault-a ss -ltn` | `Recv-Q` mayor que `Send-Q` |

Un contador distinto de cero no es una prueba; que **crezca** entre dos lecturas, sí. Compáralo con el tiempo de cada vuelta en los logs.

Al terminar, borra el contenedor y repite con las demás letras:

```bash
docker rm -f fault-a
```

Durante el fallo de CPU, mira también lo que guardó `host-collector` y compara `cpu_percent` con `cpu_pressure`. Lo necesitas en el informe. La [teoría 5](../1-teoria/05-cgroups-y-limites.md) explica por qué no coinciden.

## Paso 6. El informe

Completa `informe-04.md`. En la tabla, la columna **Recurso** lleva una sola palabra en minúsculas, y **Prueba**, el dato con su origen. Por ejemplo, con cifras inventadas: `nr_throttled pasa de 90 a 140 en 5 s (cpu.stat)`.

Borra los comentarios `<!-- -->` al responder.

## Requisitos verificables

1. El proyecto arranca sano y `host-collector` queda encendido
2. `host.py` cumple el contrato de pruebas, sin modificarlo
3. Llegan muestras nuevas y válidas a `host_samples`
4. `host-collector` se detiene en orden, con código 0 y en menos de 5 segundos
5. `host_samples` y todas sus columnas están documentadas en la base de datos
6. `centinela_app` puede añadir muestras, pero no cambiarlas ni borrarlas
7. Todos los contenedores tienen límite de CPU, memoria, procesos y logs
8. `host-collector` no tiene root, volúmenes, puertos ni acceso a procesos del equipo
9. Ninguna contraseña aparece en la línea de comandos de un proceso, y el recolector no lee órdenes ajenas
10. Con los cinco fallos activos, el servicio responde siempre `200` en menos de 2 segundos
11. `informe-04.md` identifica el recurso de los cinco fallos
12. Cada diagnóstico cita una prueba tomada del contenedor
13. `informe-04.md` tiene tus respuestas en lugar de las instrucciones

La comprobación 11 dice cuántos aciertos tienes, no cuáles. `faults/run.py` contiene la respuesta: leerlo pasa la comprobación, pero no la defensa, donde diagnosticarás un fallo en directo.

Guarda primero tus cambios en Git y después ejecuta la verificación. Enciende los cinco fallos a la vez durante unos segundos:

```bash
cd ~/aiops-gimnasio
git add .
git status --short
git commit -m "feat: collect host metrics and diagnose faults"
cd ~/bc-aiops
ENTREGA=~/aiops-gimnasio ./scripts/verificar-semana.sh 04
```

En `git status` no puede aparecer nada de `secrets/`.

## Entregar

Con las 13 comprobaciones en verde:

```bash
cd ~/aiops-gimnasio
git tag week-04
docker compose --profile lab down
```

## Si quieres ir más lejos

`host_samples` gana 5760 filas al día y nadie las borra. Diseña quién debería hacerlo, sabiendo que `centinela_app` no puede: qué usuario, cada cuánto y cuántos días conservas. Escríbelo antes de programarlo.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 5. Un recolector mínimo](../2-practicas/05-recolector.md) | [Libros gratuitos de la semana 04 →](../4-recursos/ebooks-free/README.md) |
