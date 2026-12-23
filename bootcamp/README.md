# Bootcamp AIOps: índice de semanas

43 semanas · 14 h por semana · 602 horas. De programación básica a diseñar y defender una plataforma AIOps.

✅ semana publicada y verificada. ⬜ semana sin escribir: no lleva enlace. El contenido se escribe en orden.

## Antes de empezar

1. [Prepara tu equipo](../docs/setup-entorno.md).
2. [Conoce el proyecto hilo conductor](../docs/proyecto-hilo-conductor.md).
3. [Entiende cómo se comprueba tu entrega](../docs/autograding.md).

## Semanas

### Fase 1 — Base operable (S01-04, 56 h)

Al terminar, el aprendiz levanta, explica y diagnostica un servicio real con su base de datos.

| Semana | Tema | Estado |
|:--:|---|:--:|
| [01](week-01-que_es_aiops/README.md) | [Qué es AIOps: problema, madurez, límites y laboratorio](week-01-que_es_aiops/README.md) | ✅ |
| [02](week-02-docker_y_compose/README.md) | [Docker y Compose sobre Ubuntu 24.04](week-02-docker_y_compose/README.md) | ✅ |
| [03](week-03-fastapi_uv_y_postgresql/README.md) | [Servicio FastAPI con uv y PostgreSQL](week-03-fastapi_uv_y_postgresql/README.md) | ✅ |
| [04](week-04-linux_y_redes_para_operar/README.md) | [Linux y redes para operar: CPU, memoria, disco, HTTP y DNS](week-04-linux_y_redes_para_operar/README.md) | ✅ |

### Fase 2 — Telemetría y datos (S05-10, 84 h)

Al terminar, el aprendiz convierte lo que hace el sistema en datos fiables y etiquetados.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 05 | Métricas con Prometheus y PromQL | ⬜ |
| 06 | Logs estructurados y Loki | ⬜ |
| 07 | Trazas y OpenTelemetry | ⬜ |
| 08 | Dashboards, SLO, error budget y alertas | ⬜ |
| 09 | Inyección de fallos y dataset de incidentes etiquetado | ⬜ |
| 10 | Tubería de datos operativos en PostgreSQL | ⬜ |

### Fase 3 — Detección y predicción (S11-19, 126 h)

Al terminar, el aprendiz detecta y predice con modelos medidos contra una línea base.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 11 | Exploración estadística de telemetría | ⬜ |
| 12 | Series temporales: tendencia, estacionalidad y ruido | ⬜ |
| 13 | Anomalías estadísticas y puntos de cambio | ⬜ |
| 14 | Fundamentos de ML con datos operativos | ⬜ |
| 15 | Anomalías multivariantes con ML | ⬜ |
| 16 | Evaluar detectores: eventos, umbrales y coste del ruido | ⬜ |
| 17 | Forecasting y planificación de capacidad | ⬜ |
| 18 | Minería de logs: plantillas, embeddings y secuencias | ⬜ |
| 19 | Deep learning para telemetría en CPU | ⬜ |

### Fase 4 — De la señal al incidente (S20-24, 70 h)

Al terminar, el aprendiz pasa de cientos de alertas a un incidente con causa probable.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 20 | Deduplicación y correlación de alertas | ⬜ |
| 21 | Topología y grafos de dependencias | ⬜ |
| 22 | Causa raíz I: ranking con métricas, trazas y cambios | ⬜ |
| 23 | Causa raíz II: inferencia causal | ⬜ |
| 24 | Gestión de incidentes, riesgo de cambios y consola del operador | ⬜ |

### Fase 5 — LLM y agentes (S25-30, 84 h)

Al terminar, el aprendiz construye un agente que investiga con evidencia y dentro de sus permisos.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 25 | LLM en operaciones: modelo local y salidas estructuradas | ⬜ |
| 26 | RAG de runbooks y postmortems con pgvector | ⬜ |
| 27 | Tools y servidores MCP de solo lectura | ⬜ |
| 28 | Agente investigador de incidentes | ⬜ |
| 29 | Evals de agentes: incidentes de referencia y trayectorias | ⬜ |
| 30 | Seguridad: prompt injection en logs, datos personales y permisos | ⬜ |

### Fase 6 — Remediación autónoma (S31-34, 56 h)

Al terminar, el aprendiz corrige fallos de forma automática, reversible y auditada.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 31 | Runbooks como código y remediación determinista | ⬜ |
| 32 | Kubernetes para AIOps con kind | ⬜ |
| 33 | Autoescalado predictivo y entrega progresiva | ⬜ |
| 34 | Autonomía controlada: políticas, aprobación, rollback y auditoría | ⬜ |

### Fase 7 — Operar la IA (S35-38, 56 h)

Al terminar, el aprendiz mantiene modelos y LLM en producción como cualquier otro servicio.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 35 | MLOps I: experimentos, datos y modelos versionados | ⬜ |
| 36 | MLOps II: CI/CD de modelos, shadow, canary, drift y reentrenamiento | ⬜ |
| 37 | LLMOps: gateway, trazas GenAI, prompts versionados y evals en CI | ⬜ |
| 38 | Servir modelos: cuantización, batching, colas, SLO y coste | ⬜ |

### Fase 8 — Plataforma y maestría (S39-43, 70 h)

Al terminar, el aprendiz diseña, gobierna y defiende una plataforma AIOps completa.

| Semana | Tema | Estado |
|:--:|---|:--:|
| 39 | Streaming, detección en línea y escala | ⬜ |
| 40 | Fiabilidad de la plataforma: meta-monitoreo y degradación segura | ⬜ |
| 41 | Gobierno, riesgo, FinOps y medición del valor | ⬜ |
| 42 | Capstone I: integración y endurecimiento | ⬜ |
| 43 | Capstone II: game day a ciegas, postmortem y defensa | ⬜ |

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Temario detallado](../docs/temario.md) | [Semana 01 — Qué es AIOps →](week-01-que_es_aiops/README.md) |
