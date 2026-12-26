# Rúbrica de la semana 03

Se aprueba con 70 de 100 y todas las comprobaciones automáticas en verde.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## Conocimiento (30 puntos)

Responde por escrito, con tus palabras y sin consultar. Cada respuesta vale 5 puntos: la mitad por el concepto y la mitad por aplicarlo a tu dominio.

1. ¿Por qué quedarse sin existencias es un `409` y no un `500`? ¿Qué error cometería tu monitoreo si los confundes?
2. ¿Qué hace que un parámetro sea seguro y un `f"..."` no? Usa un ejemplo de tu dominio.
3. Dos personas piden a la vez la última unidad. Explica qué ocurre en PostgreSQL con tu consulta.
4. ¿Qué usuarios de base de datos hay, qué puede cada uno y durante cuánto tiempo se usa?
5. Tienes que añadir una columna obligatoria a una tabla con datos. ¿Qué pasos das y por qué en ese orden?
6. PostgreSQL se cae. ¿Por qué `/health` debe seguir en `200`?

## Desempeño (40 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| API | 8 | Los códigos y los mensajes son los correctos y ninguno revela datos internos |
| Datos | 8 | Las reglas de la base de datos impiden estados imposibles aunque la API falle |
| Defensas | 12 | Demuestras en vivo tres ataques y nombras la barrera que detiene cada uno |
| Diagnóstico | 12 | Ante un fallo provocado por el instructor, llegas a la causa con las respuestas, los logs y `psql` |

## Producto (30 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| Servicio | 12 | Consultas en un solo archivo, con parámetros, y permisos mínimos por tabla |
| Pruebas | 8 | Tus pruebas cubren reglas de tu dominio y fallan si rompes el código |
| `informe-03.md` | 10 | Incluye salidas reales y al menos dos riesgos con su motivo |

Entregar resultados copiados de otro dominio, o que no puedes explicar, anula el producto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Glosario de la semana 03](5-glosario/README.md) | [Semana 04 — Linux y redes para operar →](../week-04-linux_y_redes_para_operar/README.md) |
