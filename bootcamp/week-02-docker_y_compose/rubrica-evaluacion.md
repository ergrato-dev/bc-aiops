# Rúbrica de la semana 02

Se aprueba con 70 de 100 y todas las comprobaciones automáticas en verde.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## Conocimiento (30 puntos)

Responde por escrito, con tus palabras y sin consultar. Cada respuesta vale 5 puntos: la mitad por el concepto y la mitad por aplicarlo a tu dominio.

1. ¿Por qué un contenedor aísla menos que una máquina virtual? ¿Qué cambia eso en un servidor compartido?
2. ¿Por qué el orden de las instrucciones de un Dockerfile cambia el tiempo de construcción?
3. Alguien subió una contraseña dentro de una imagen y luego publicó otra sin ella. ¿Qué queda por hacer y por qué?
4. Un contenedor termina con código 137. ¿Cómo distingues falta de memoria de una parada forzada?
5. ¿Qué hace que tu carga sea idempotente? ¿Qué pasaría sin ello?
6. Elige dos defensas de tu `compose.yaml` y explica qué ataque frena cada una y cuál no.

## Desempeño (40 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| Construcción | 8 | La imagen se construye desde cero y una modificación de código reutiliza las dependencias |
| Datos | 8 | La clave primaria identifica el incidente y las descripciones aclaran unidad y valores |
| Defensas | 12 | Demuestras en vivo que las cuatro pruebas del intruso fallan y el servicio sigue funcionando |
| Diagnóstico | 12 | Ante un fallo provocado por el instructor, llegas a la causa con `ps`, `logs` e `inspect` |

## Producto (30 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| `compose.yaml` y `Dockerfile` | 12 | Se entienden sin explicación oral y no conceden permisos de más |
| `store.py` y `schema.sql` | 8 | Consultas con parámetros, sin SQL armado con texto |
| `informe-02.md` | 10 | Incluye pruebas reales, un riesgo pendiente y cómo lo resolverías |

Entregar resultados copiados de otro dominio, o que no puedes explicar, anula el producto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Glosario de la semana 02](5-glosario/README.md) | [Semana 03 — Servicio FastAPI con uv y PostgreSQL →](../week-03-fastapi_uv_y_postgresql/README.md) |
