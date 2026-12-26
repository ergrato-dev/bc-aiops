# Rúbrica de la semana 04

Se aprueba con 70 de 100 y todas las comprobaciones automáticas en verde.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## Conocimiento (30 puntos)

Responde por escrito, con tus palabras y sin consultar. Cada respuesta vale 5 puntos: la mitad por el concepto y la mitad por aplicarlo a tu dominio.

1. Un contenedor terminó con código `137`. Nombra dos causas y el dato que las distingue.
2. Explica por qué el uso de CPU necesita dos lecturas y por qué `iowait` no cuenta como ocupada.
3. ¿Qué diferencia hay entre utilización y saturación? Pon un ejemplo de tu servicio.
4. Compara `Connection refused` con `Connection timed out`: qué demuestra cada uno.
5. El equipo tiene CPU libre y tu servicio va lento. Explica cómo es posible y qué mirarías.
6. ¿Por qué un agente de monitoreo con acceso a `docker.sock` es un riesgo?

## Desempeño (40 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| Diagnostica con método | 12 | Recorre los recursos en orden y dice cuáles descartó |
| Aporta pruebas | 12 | Cada causa se apoya en un contador que cambia con el fallo |
| Calcula bien | 8 | Explica cada operación de `host.py` con números de su equipo |
| Observa con mínimos permisos | 8 | Justifica qué accesos no tiene el recolector y qué pierde por ello |

## Producto (30 puntos)

| Criterio | Puntos | Se cumple cuando |
|---|:--:|---|
| El recolector funciona | 12 | Mide, guarda, tolera un kernel sin PSI y se cierra en orden |
| Los límites contienen los fallos | 10 | El servicio responde con los cinco fallos activos |
| El informe es claro | 8 | Otra persona llega a la misma conclusión con sus pruebas |

Entregar resultados copiados de otro dominio, o que no puedes explicar, anula el producto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Glosario de la semana 04](5-glosario/README.md) | — |
