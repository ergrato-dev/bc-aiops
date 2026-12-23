# Temario detallado

Qué logras, qué estudias, qué practicas y qué entregas cada semana. El estado de publicación está en el [índice de semanas](../bootcamp/README.md).

## Fase 1 — Base operable

### Semana 01 — Qué es AIOps: problema, madurez, límites y laboratorio

- **Logras:** reduces a mano una tormenta de alertas y mides cuánto ruido quitaste.
- **Teoría:** ciclo observar-detectar-decidir-actuar; niveles de madurez; cuándo no usar IA; MTTD, MTTR y ruido.
- **Prácticas:** preparar el equipo; leer alertas; agrupar y deduplicar con Python estándar; medir.
- **Proyecto:** primer resumen de incidentes de `centinela`.

### Semana 02 — Docker y Compose sobre Ubuntu 24.04

- **Logras:** empaquetas un programa y lo levantas igual en cualquier equipo.
- **Teoría:** imagen y contenedor; capas; redes y volúmenes; Compose; healthchecks y límites.
- **Prácticas:** primer contenedor; Dockerfile desde Ubuntu 24.04 con uv; volúmenes y PostgreSQL; Compose.
- **Proyecto:** `centinela` en contenedores con PostgreSQL.

### Semana 03 — Servicio FastAPI con uv y PostgreSQL

- **Logras:** construyes el servicio que operarás durante todo el bootcamp.
- **Teoría:** HTTP y API; validación; SQL y transacciones; migraciones; pruebas; configuración.
- **Prácticas:** API mínima; esquema comentado; consultas seguras; pruebas.
- **Proyecto:** servicio de tu dominio con base de datos.

### Semana 04 — Linux y redes para operar: CPU, memoria, disco, HTTP y DNS

- **Logras:** encuentras qué recurso está saturado sin adivinar.
- **Teoría:** procesos y señales; CPU, memoria y disco; método USE; DNS, TCP y HTTP; cgroups.
- **Prácticas:** diagnosticar CPU, memoria, disco y red con fallos provocados.
- **Proyecto:** informe de diagnóstico y recolector del host.

## Fase 2 — Telemetría y datos

### Semana 05 — Métricas con Prometheus y PromQL

- **Logras:** mides tráfico, errores y latencia y los consultas.
- **Teoría:** tipos de métrica; modelo pull; cardinalidad; rate; histogramas y percentiles; RED.
- **Prácticas:** instrumentar; recolectar; consultar; reglas de grabación.
- **Proyecto:** métricas RED de tu servicio.

### Semana 06 — Logs estructurados y Loki

- **Logras:** sigues una petición por sus logs sin exponer datos personales.
- **Teoría:** eventos; JSON; correlación; labels; LogQL; retención.
- **Prácticas:** structlog; recolección; consultas; redacción de datos.
- **Proyecto:** logs correlacionados y consultables.

### Semana 07 — Trazas y OpenTelemetry

- **Logras:** ves en qué servicio se va el tiempo.
- **Teoría:** spans y contexto; propagación; Collector; muestreo; exemplars.
- **Prácticas:** instrumentar; propagar; Collector; de métrica a traza.
- **Proyecto:** trazas de extremo a extremo.

### Semana 08 — Dashboards, SLO, error budget y alertas

- **Logras:** alertas por lo que sufre el usuario.
- **Teoría:** SLI y SLO; error budget; burn rate; alertas accionables.
- **Prácticas:** dashboard como código; SLO; Alertmanager; pruebas de reglas.
- **Proyecto:** SLO y alertas de tu servicio.

### Semana 09 — Inyección de fallos y dataset de incidentes etiquetado

- **Logras:** creas la verdad de referencia que medirá todo lo demás.
- **Teoría:** hipótesis; radio de impacto; tipos de fallo; etiquetas; reproducibilidad.
- **Prácticas:** carga; fallos de red y recursos; experimentos; etiquetado.
- **Proyecto:** dataset versionado de incidentes.

### Semana 10 — Tubería de datos operativos en PostgreSQL

- **Logras:** tienes señales limpias, alineadas y consultables.
- **Teoría:** ingesta idempotente; tiempo de evento; huecos; particiones; calidad y features.
- **Prácticas:** extraer; cargar; particionar; validar.
- **Proyecto:** capa de datos de `centinela`.

## Fase 3 — Detección y predicción

### Semana 11 — Exploración estadística de telemetría

- **Logras:** describes lo normal antes de buscar lo raro.
- **Teoría:** distribuciones; robustez; colas largas; correlación; muestreo.
- **Prácticas:** resumir; graficar; comparar periodos; intervalos.
- **Proyecto:** informe de comportamiento normal.

### Semana 12 — Series temporales: tendencia, estacionalidad y ruido

- **Logras:** separas patrón y sorpresa.
- **Teoría:** estacionariedad; autocorrelación; descomposición STL; calendario.
- **Prácticas:** remuestrear; descomponer; residuos; líneas base.
- **Proyecto:** línea base estacional.

### Semana 13 — Anomalías estadísticas y puntos de cambio

- **Logras:** detectas desviaciones con métodos explicables.
- **Teoría:** z-score, MAD, EWMA y CUSUM; puntos de cambio; umbrales dinámicos.
- **Prácticas:** implementar; ajustar; comparar; explicar.
- **Proyecto:** primer detector de `centinela`.

### Semana 14 — Fundamentos de ML con datos operativos

- **Logras:** entrenas sin engañarte con los datos.
- **Teoría:** supervisado y no supervisado; fuga de datos; división temporal; métricas.
- **Prácticas:** features; árboles; validación temporal; calibración.
- **Proyecto:** clasificador de fallos con línea base.

### Semana 15 — Anomalías multivariantes con ML

- **Logras:** detectas lo que ninguna métrica muestra sola.
- **Teoría:** Isolation Forest; LOF; PCA; escalado; explicabilidad.
- **Prácticas:** entrenar; comparar; explicar; empaquetar.
- **Proyecto:** detector multivariante.

### Semana 16 — Evaluar detectores: eventos, umbrales y coste del ruido

- **Logras:** eliges detector con números, no con impresiones.
- **Teoría:** métricas por evento; retraso; coste asimétrico; incertidumbre.
- **Prácticas:** puntuar; umbral por coste; bootstrap; informe.
- **Proyecto:** banco de pruebas de detectores.

### Semana 17 — Forecasting y planificación de capacidad

- **Logras:** avisas antes de que un recurso se agote.
- **Teoría:** líneas base; ETS; boosting; intervalos; backtesting.
- **Prácticas:** predecir; validar; agotamiento de disco; capacidad.
- **Proyecto:** pronóstico y aviso de capacidad.

### Semana 18 — Minería de logs: plantillas, embeddings y secuencias

- **Logras:** encuentras el mensaje nuevo entre millones repetidos.
- **Teoría:** plantillas con Drain; conteos; embeddings; secuencias.
- **Prácticas:** extraer; vectorizar; detectar novedades; agrupar.
- **Proyecto:** detector de logs.

### Semana 19 — Deep learning para telemetría en CPU

- **Logras:** sabes cuándo una red neuronal compensa y cuándo no.
- **Teoría:** tensores; autoencoders; redes temporales; modelos fundacionales.
- **Prácticas:** entrenar; reconstruir; exportar; comparar coste.
- **Proyecto:** comparación honesta con el detector simple.

## Fase 4 — De la señal al incidente

### Semana 20 — Deduplicación y correlación de alertas

- **Logras:** conviertes una tormenta en un solo incidente.
- **Teoría:** evento, alerta e incidente; huellas; ventanas; agrupación; supresión.
- **Prácticas:** normalizar; deduplicar; agrupar; medir compresión.
- **Proyecto:** motor de correlación.

### Semana 21 — Topología y grafos de dependencias

- **Logras:** calculas a quién afecta un fallo.
- **Teoría:** grafos; topología desde trazas; caducidad; radio de impacto.
- **Prácticas:** extraer; recorrer; versionar; cruzar con alertas.
- **Proyecto:** topología viva.

### Semana 22 — Causa raíz I: ranking con métricas, trazas y cambios

- **Logras:** entregas sospechosos ordenados con su evidencia.
- **Teoría:** síntoma y causa; ranking; paseo aleatorio; cambios; top-k.
- **Prácticas:** puntuar; propagar; cruzar cambios; evaluar.
- **Proyecto:** ranking de causas.

### Semana 23 — Causa raíz II: inferencia causal

- **Logras:** distingues causa de coincidencia.
- **Teoría:** DAG; confusores; intervención; contrafactuales; límites de Granger.
- **Prácticas:** modelar; ajustar; refutar; comparar.
- **Proyecto:** análisis causal con supuestos declarados.

### Semana 24 — Gestión de incidentes, riesgo de cambios y consola del operador

- **Logras:** llevas un incidente de la alerta al postmortem.
- **Teoría:** roles; severidad; riesgo de cambios; postmortem; diseño para guardia.
- **Prácticas:** ciclo de vida; riesgo; consola con pnpm; postmortem.
- **Proyecto:** consola de incidentes.

## Fase 5 — LLM y agentes

### Semana 25 — LLM en operaciones: modelo local y salidas estructuradas

- **Logras:** obtienes respuestas que un programa puede validar.
- **Teoría:** tokens; contexto; muestreo; esquemas; alucinación; línea base.
- **Prácticas:** modelo local; JSON validado; resumen; medir.
- **Proyecto:** resumen estructurado de incidentes.

### Semana 26 — RAG de runbooks y postmortems con pgvector

- **Logras:** respondes con la fuente citada o dices que no lo sabes.
- **Teoría:** fragmentos; embeddings; búsqueda híbrida; recall; abstención.
- **Prácticas:** indexar; buscar; citar; evaluar.
- **Proyecto:** buscador de conocimiento operativo.

### Semana 27 — Tools y servidores MCP de solo lectura

- **Logras:** das acceso a telemetría sin dar las llaves.
- **Teoría:** contratos; MCP; mínimo privilegio; límites; errores útiles.
- **Prácticas:** diseñar tools; servidor MCP; permisos; pruebas.
- **Proyecto:** servidor MCP de observabilidad.

### Semana 28 — Agente investigador de incidentes

- **Logras:** un agente plantea hipótesis y las contrasta.
- **Teoría:** bucle del agente; estado; presupuesto; evidencia; parada.
- **Prácticas:** bucle propio; hipótesis; límites; trazado.
- **Proyecto:** agente de investigación.

### Semana 29 — Evals de agentes: incidentes de referencia y trayectorias

- **Logras:** sabes si un cambio mejora o empeora el agente.
- **Teoría:** casos de referencia; trayectorias; juez LLM; varianza; regresión.
- **Prácticas:** construir casos; puntuar; calibrar juez; comparar.
- **Proyecto:** suite de evals.

### Semana 30 — Seguridad: prompt injection en logs, datos personales y permisos

- **Logras:** un log malicioso no controla a tu agente.
- **Teoría:** amenazas; inyección indirecta; redacción; aislamiento; salida.
- **Prácticas:** atacar en laboratorio; aislar; redactar; probar.
- **Proyecto:** defensas probadas del agente.

## Fase 6 — Remediación autónoma

### Semana 31 — Runbooks como código y remediación determinista

- **Logras:** corriges fallos conocidos sin LLM.
- **Teoría:** idempotencia; precondiciones; locks; circuit breaker; verificación.
- **Prácticas:** escribir; simular; ejecutar; revertir.
- **Proyecto:** motor de runbooks.

### Semana 32 — Kubernetes para AIOps con kind

- **Logras:** operas tu sistema en un clúster local.
- **Teoría:** pods; deployments; services; probes; recursos; eventos; RBAC.
- **Prácticas:** crear clúster; desplegar; romper; diagnosticar.
- **Proyecto:** sistema en Kubernetes.

### Semana 33 — Autoescalado predictivo y entrega progresiva

- **Logras:** escalas antes del pico y frenas un mal despliegue.
- **Teoría:** HPA; señales; predicción; canary; análisis automático.
- **Prácticas:** escalar; predecir; canary; revertir.
- **Proyecto:** escalado y canary medidos.

### Semana 34 — Autonomía controlada: políticas, aprobación, rollback y auditoría

- **Logras:** decides qué puede hacer la máquina sola.
- **Teoría:** niveles de autonomía; política como código; aprobación; parada; auditoría.
- **Prácticas:** políticas; aprobación; rollback; auditoría.
- **Proyecto:** remediación gobernada.

## Fase 7 — Operar la IA

### Semana 35 — MLOps I: experimentos, datos y modelos versionados

- **Logras:** reproduces cualquier modelo que hayas publicado.
- **Teoría:** linaje; registro; reproducibilidad; tarjetas de modelo.
- **Prácticas:** registrar; versionar; reproducir; promover.
- **Proyecto:** registro de modelos.

### Semana 36 — MLOps II: CI/CD de modelos, shadow, canary, drift y reentrenamiento

- **Logras:** cambias un modelo sin sorpresas.
- **Teoría:** puertas de calidad; shadow; canary; tipos de drift; reentrenamiento.
- **Prácticas:** CI; shadow; detectar drift; revertir.
- **Proyecto:** entrega continua de modelos.

### Semana 37 — LLMOps: gateway, trazas GenAI, prompts versionados y evals en CI

- **Logras:** cada llamada a un LLM es trazable y tiene límite.
- **Teoría:** gateway; convenciones GenAI; caché; versiones; evals en CI.
- **Prácticas:** gateway; trazas; presupuesto; regresión.
- **Proyecto:** gateway de LLM.

### Semana 38 — Servir modelos: cuantización, batching, colas, SLO y coste

- **Logras:** dimensionas inferencia con datos.
- **Teoría:** latencia por token; cuantización; batching; colas; coste.
- **Prácticas:** medir; cuantizar; encolar; dimensionar.
- **Proyecto:** servicio de inferencia con SLO.

## Fase 8 — Plataforma y maestría

### Semana 39 — Streaming, detección en línea y escala

- **Logras:** detectas mientras los datos llegan.
- **Teoría:** particiones; ventanas; marcas de agua; entrega; contrapresión.
- **Prácticas:** publicar; ventanas; reprocesar; escalar.
- **Proyecto:** detección en streaming.

### Semana 40 — Fiabilidad de la plataforma: meta-monitoreo y degradación segura

- **Logras:** tu AIOps falla sin arrastrar al sistema.
- **Teoría:** fallos correlacionados; dead man switch; degradación; recuperación.
- **Prácticas:** vigilar; romper; degradar; restaurar.
- **Proyecto:** plan de continuidad probado.

### Semana 41 — Gobierno, riesgo, FinOps y medición del valor

- **Logras:** demuestras el valor y respondes por el riesgo.
- **Teoría:** marcos de riesgo de IA; inventario; coste; medición causal del valor.
- **Prácticas:** inventariar; evaluar riesgo; costear; medir.
- **Proyecto:** expediente de gobierno.

### Semana 42 — Capstone I: integración y endurecimiento

- **Logras:** todas las capas funcionan juntas.
- **Teoría:** revisión de arquitectura; pruebas de sistema; modelo de amenazas.
- **Prácticas:** integrar; cargar; atacar; recuperar.
- **Proyecto:** versión candidata.

### Semana 43 — Capstone II: game day a ciegas, postmortem y defensa

- **Logras:** respondes a un fallo desconocido y defiendes tus decisiones.
- **Teoría:** conducción de game day; comunicación; defensa técnica.
- **Prácticas:** ensayo; game day; postmortem; defensa.
- **Proyecto:** entrega final evaluada.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Versiones del stack](stack-versions.md) | [Bootcamp AIOps: índice de semanas →](../bootcamp/README.md) |
