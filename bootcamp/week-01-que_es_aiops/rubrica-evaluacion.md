# Rúbrica de la semana 01

Se aprueba con 70 de 100 y todas las comprobaciones automáticas en verde.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## Conocimiento (30 puntos)

Responde por escrito, con tus palabras y sin consultar. Cada respuesta vale 5 puntos: la mitad por el concepto y la mitad por aplicarlo a tu dominio.

1. Explica con un ejemplo la diferencia entre alerta, episodio e incidente.
2. Un fallo en la base de datos produce avisos en otros dos servicios. ¿Por qué?
3. ¿Por qué el ruido quitado no basta para decir que un agrupador es bueno?
4. Calcula precisión y cobertura con 4 incidentes reales, 5 propuestas y 3 aciertos.
5. ¿Qué diferencia hay entre los niveles 2 y 3 de madurez?
6. Da un caso en el que no usarías IA y explica qué usarías.

## Desempeño (40 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| Exploración de datos | 10 | Obtienes conteos por gravedad, servicio y hora, y explicas lo que muestran |
| Deduplicación | 10 | Explicas qué ocurre con un límite demasiado corto y con uno demasiado largo |
| Agrupación | 10 | Señalas un caso en el que la ventana agrupa mal y dices por qué |
| Medición | 10 | Interpretas la tabla de ventanas sin quedarte con la cifra más alta |

## Producto (30 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| Comprobaciones automáticas | 15 | Pasan las 8 |
| Umbral justificado | 6 | `MIN_REPEATS` se apoya en conteos de tus datos |
| Límites declarados | 6 | El informe describe un incidente concreto que tu regla no vería |
| Código legible | 3 | Nombres claros y ninguna función que haga dos cosas |

Entregar resultados copiados de otro dominio, o que no puedes explicar, anula el producto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Glosario de la semana 01](5-glosario/README.md) | [Semana 02 — Docker y Compose →](../week-02-docker_y_compose/README.md) |
