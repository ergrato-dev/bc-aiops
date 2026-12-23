# Semana 02 — Docker y Compose

> «En mi equipo funciona» no sirve a las tres de la mañana. Esta semana metes `centinela` en un contenedor, le das una base de datos y después lo atacas para ver hasta dónde llegaría un intruso.

## Objetivos

Al terminar eres capaz de:

- Explicar qué aísla un contenedor y qué no.
- Escribir un Dockerfile desde Ubuntu 24.04 que aproveche la caché y no use root.
- Conservar datos en un volumen y cargar los mismos datos dos veces sin duplicarlos.
- Levantar un sistema con Compose, healthchecks y límites de memoria.
- Reducir lo que puede hacer un atacante dentro de un contenedor, y demostrarlo.
- Decidir con criterio sobre las vulnerabilidades que encuentra un analizador.

## Prerrequisitos

- [Semana 01](../week-01-que_es_aiops/README.md) terminada: usas su proyecto y sus prácticas.
- Docker instalado según la [preparación del entorno](../../docs/setup-entorno.md).
- Unos 3 GB libres en disco.

## Contenidos

| Teoría | Qué aprendes | Tiempo |
|---|---|:--:|
| [Imagen y contenedor](1-teoria/01-imagen-y-contenedor.md) | Aislamiento, nombres de imagen y códigos de salida | 35 min |
| [Dockerfile y capas](1-teoria/02-dockerfile-y-capas.md) | Instrucciones, caché y secretos que no se borran | 40 min |
| [Redes, volúmenes y secretos](1-teoria/03-redes-volumenes-y-secretos.md) | Conectar, conservar y proteger | 35 min |
| [Compose, salud y límites](1-teoria/04-compose-y-salud.md) | Healthchecks, memoria e idempotencia | 35 min |
| [Seguridad de contenedores](1-teoria/05-seguridad-de-contenedores.md) | Mínimo privilegio y cadena de suministro | 35 min |

| Práctica | Qué haces | Tiempo |
|---|---|:--:|
| [Tu primer contenedor](2-practicas/01-primer-contenedor.md) | Creas, miras, detienes y borras | 60 min |
| [Construir una imagen](2-practicas/02-construir-una-imagen.md) | Empaquetas el deduplicador sin root | 75 min |
| [Datos que sobreviven](2-practicas/03-datos-que-sobreviven.md) | Pierdes datos a propósito y los conservas | 60 min |
| [Todo junto con Compose](2-practicas/04-compose.md) | Guardas episodios en PostgreSQL | 75 min |
| [Seguridad y diagnóstico](2-practicas/05-seguridad-y-diagnostico.md) | Atacas, cierras, analizas y diagnosticas | 90 min |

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

1. `Dockerfile` y `.dockerignore`.
2. `compose.yaml` y `.env.example`, sin secretos.
3. `schema.sql` y `store.py`, que guardan los incidentes en PostgreSQL.
4. `informe-02.md`, con tus decisiones, tus ataques y los riesgos que quedan.

## Verificación

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-tu-dominio ./scripts/verificar-semana.sh 02
```

Tienen que pasar las 12 comprobaciones. La [rúbrica](rubrica-evaluacion.md) explica cómo se evalúa el resto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Rúbrica de la semana 01](../week-01-que_es_aiops/rubrica-evaluacion.md) | [Imagen y contenedor →](1-teoria/01-imagen-y-contenedor.md) |
