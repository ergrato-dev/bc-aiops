# Semana 04 — Linux y redes para operar

> «Va lento» no es un diagnóstico. Esta semana aprendes a recorrer los recursos uno por uno hasta encontrar el saturado, con una prueba y sin adivinar.

## Objetivos

Al terminar eres capaz de:

- Explicar qué le pasó a un proceso por su estado, su señal y su código de salida.
- Calcular el uso de CPU, memoria y disco desde los datos del kernel.
- Aplicar el método USE: utilización, saturación y errores de cada recurso.
- Decir en qué paso falla una petición: DNS, TCP, TLS o HTTP.
- Distinguir un equipo saturado de un contenedor que choca con su propio límite.
- Usar límites como defensa y recolectar datos sin pedir privilegios.

## Prerrequisitos

- [Semana 03](../week-03-fastapi_uv_y_postgresql/README.md) terminada: partes de su `compose.yaml` y de su servicio.

## Contenidos

| Teoría | Qué aprendes | Tiempo |
|---|---|:--:|
| [Procesos y señales](1-teoria/01-procesos-y-senales.md) | Estados, cierre ordenado y secretos a la vista | 35 min |
| [CPU, memoria y disco](1-teoria/02-cpu-memoria-y-disco.md) | Leer `/proc` sin caer en sus trampas | 40 min |
| [El método USE](1-teoria/03-metodo-use.md) | Una lista finita en lugar de intuición | 35 min |
| [DNS, TCP y HTTP](1-teoria/04-dns-tcp-y-http.md) | Qué paso señala cada error | 35 min |
| [cgroups y límites](1-teoria/05-cgroups-y-limites.md) | Lo que gasta cada contenedor | 35 min |

| Práctica | Qué haces | Tiempo |
|---|---|:--:|
| [Procesos y señales](2-practicas/01-procesos-y-senales.md) | Pones límites y detienes procesos, bien y mal | 75 min |
| [CPU](2-practicas/02-cpu.md) | Encuentras un servicio lento que parece sano | 75 min |
| [Memoria y disco](2-practicas/03-memoria-y-disco.md) | Provocas una muerte por memoria y un disco lleno | 75 min |
| [Red](2-practicas/04-red.md) | Rompes cada paso de una petición | 75 min |
| [Un recolector mínimo](2-practicas/05-recolector.md) | Mides el equipo sin privilegios | 60 min |

## Tiempo

| Bloque | Duración |
|---|:--:|
| Teoría | 3 h |
| Prácticas | 6 h |
| Proyecto | 4 h |
| Evaluación y repaso | 1 h |
| **Total** | **14 h** |

## Entregables

Los pide el [proyecto de la semana](3-proyecto/README.md):

1. `host.py` y `collect_host.py`, el recolector del equipo.
2. La tabla `host_samples`, documentada y en la que solo se puede añadir.
3. `compose.yaml`, con límites en todos los contenedores.
4. `informe-04.md`, con el diagnóstico de cinco fallos ocultos.

## Verificación

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-tu-dominio ./scripts/verificar-semana.sh 04
```

Tienen que pasar las 13 comprobaciones. La [rúbrica](rubrica-evaluacion.md) explica cómo se evalúa el resto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Rúbrica de la semana 03](../week-03-fastapi_uv_y_postgresql/rubrica-evaluacion.md) | [Procesos y señales →](1-teoria/01-procesos-y-senales.md) |
