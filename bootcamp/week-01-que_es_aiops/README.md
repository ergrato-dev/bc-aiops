# Semana 01 — Qué es AIOps

> Una noche cualquiera, 565 alertas. Solo cinco cosas se rompieron de verdad. Esta semana construyes el primer programa que las encuentra, sin IA, y mides lo bien que lo hace.

## Objetivos

Al terminar eres capaz de:

- Explicar qué problema resuelve AIOps y cuándo no conviene usarla.
- Distinguir alerta, episodio e incidente.
- Deduplicar y agrupar alertas con Python estándar.
- Medir un agrupador contra incidentes reales: encontrados, falsos y ruido quitado.
- Justificar un umbral con datos y decir en qué casos fallará.

## Prerrequisitos

- [Entorno preparado](../../docs/setup-entorno.md): `./scripts/verificar-semana.sh --doctor` termina en verde.
- Python básico: variables, funciones, listas, diccionarios y bucles. Todo lo demás se explica al aparecer.

## Contenidos

| Teoría | Qué aprendes | Tiempo |
|---|---|:--:|
| [El problema de operar](1-teoria/01-el-problema-de-operar.md) | Servicio, fallo, alerta, episodio e incidente | 40 min |
| [Qué es AIOps](1-teoria/02-que-es-aiops.md) | El ciclo observar, detectar, decidir y actuar | 45 min |
| [Madurez y límites](1-teoria/03-madurez-y-limites.md) | Cinco niveles y cuándo no usar IA | 45 min |
| [Medir el valor](1-teoria/04-medir-el-valor.md) | Precisión, cobertura, ruido, MTTD y MTTR | 50 min |

| Práctica | Qué haces | Tiempo |
|---|---|:--:|
| [Preparar el proyecto](2-practicas/01-preparar-el-proyecto.md) | Creas un proyecto con uv y generas los datos | 60 min |
| [Leer las alertas](2-practicas/02-leer-las-alertas.md) | Exploras un CSV en la terminal y con Python | 75 min |
| [Deduplicar](2-practicas/03-deduplicar.md) | Unes repeticiones en episodios | 75 min |
| [Agrupar en incidentes](2-practicas/04-agrupar-en-incidentes.md) | Juntas episodios cercanos en el tiempo | 75 min |
| [Medir](2-practicas/05-medir.md) | Comparas tu resultado con lo que pasó de verdad | 75 min |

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

1. `dominio.json` con los datos de tu dominio.
2. `centinela.py`, que convierte alertas en incidentes.
3. `incidents.json`, el resultado.
4. `informe.md`, con tus decisiones y sus límites.

## Verificación

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-tu-dominio ./scripts/verificar-semana.sh 01
```

Tienen que pasar las 8 comprobaciones. La [rúbrica](rubrica-evaluacion.md) explica cómo se evalúa el resto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Bootcamp AIOps: índice de semanas](../README.md) | [El problema de operar →](1-teoria/01-el-problema-de-operar.md) |
