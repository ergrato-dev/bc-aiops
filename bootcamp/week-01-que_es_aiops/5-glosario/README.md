# Glosario de la semana 01

| Término | Qué significa | Ejemplo |
|---|---|---|
| **AIOps** | Aplicar datos, aprendizaje automático y modelos de lenguaje a la operación de sistemas | Agrupar 565 alertas en 5 incidentes |
| **Alerta** | Aviso emitido en un instante | `database` sin conexiones a las 02:43 |
| **Cobertura (*recall*)** | Parte de los incidentes reales que encontraste | 5 de 5 = 100 % |
| **Episodio** | La misma alerta repetida mientras dura | 46 repeticiones de `QueueBacklog` |
| **Falso positivo** | Aviso sobre algo que no era un problema | `HealthCheckFailed` a las 13:18 |
| **Fatiga de alertas** | Dejar de atender avisos porque casi todos son inútiles | Silenciar el teléfono de guardia |
| **Fuga de datos** | Usar durante el trabajo información que en producción no existe | Leer `truth.csv` desde `centinela.py` |
| **Huella (*fingerprint*)** | Datos que identifican una misma alerta | `(service, name)` |
| **Incidente** | Problema real que afecta al servicio | La base de datos se quedó sin conexiones |
| **Línea base** | Resultado sencillo que cualquier mejora debe superar | Ventana de 10 min: 5/5 y 3 falsos |
| **MTTD** | Tiempo medio desde el fallo hasta el aviso | 2 minutos |
| **MTTR** | Tiempo medio desde el fallo hasta la recuperación | 39 minutos |
| **Precisión** | Parte de tus avisos que era real | 5 de 8 = 62,5 % |
| **Ruido** | Alertas que no exigen hacer nada | Un pico de CPU de segundos |
| **UTC** | Hora universal de referencia | `+00:00` al final de la fecha |
| **Verdad de referencia** | Lista de lo que ocurrió de verdad | `data/truth.csv` |

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Enlaces de la semana 01](../4-recursos/webgrafia/README.md) | [Rúbrica de la semana 01 →](../rubrica-evaluacion.md) |
