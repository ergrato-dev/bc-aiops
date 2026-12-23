# El problema de operar

Escribir un programa es una parte del trabajo. **Operarlo** es la otra: mantenerlo disponible, rápido y correcto mientras otras personas lo usan.

## Un ejemplo

La biblioteca del barrio tiene una aplicación para prestar libros. Por dentro son cuatro piezas:

| Servicio | ¿Qué hace? | ¿Qué pasa si falla? |
|---|---|---|
| `gateway` | Recibe todas las peticiones y las reparte | Nadie entra |
| `api` | Aplica las reglas: ¿puede esta persona llevarse el libro? | No hay préstamos |
| `database` | Guarda libros, personas y préstamos | Falla la `api`, y con ella el `gateway` |
| `notifications` | Avisa cuando vence un préstamo | Los préstamos funcionan, los avisos llegan tarde |

Un **servicio** es un programa que está siempre encendido y responde a peticiones de otros.

Fíjate en la tercera fila: un fallo en `database` se ve también en `api` y en `gateway`. Un solo problema produce síntomas en varios sitios.

## De un fallo a cien avisos

Un programa de vigilancia mira cada servicio una vez por minuto. Si algo supera un límite, emite una **alerta**. Si a las 02:43 la base de datos se queda sin conexiones y tardas 39 minutos en arreglarlo:

- `database` avisa cada minuto, más o menos: 36 alertas.
- `api` avisa por errores y por lentitud: otras 69.
- `gateway` avisa por errores: otras 35.

Son 140 mensajes para **un** problema. Quien está de guardia recibe los 140. Son cifras reales de los datos que usarás en las prácticas.

## Tres palabras que no son sinónimos

| Palabra | Qué es | En el ejemplo |
|---|---|---|
| **Alerta** | Un aviso en un instante | «02:43 `database` sin conexiones» |
| **Episodio** | La misma alerta repetida mientras dura | «`database` sin conexiones de 02:43 a 03:22» |
| **Incidente** | Un problema real que afecta al servicio, con todos sus episodios | «La base de datos se quedó sin conexiones y tiró la API» |

Las personas resuelven incidentes, pero las herramientas emiten alertas. Ese salto lo haces tú a mano, de madrugada, si nadie lo automatiza.

## El coste del ruido

Una alerta es **ruido** cuando no exige hacer nada: un pico de CPU de unos segundos, por ejemplo.

El ruido no solo molesta. Quien recibe cien avisos inútiles aprende a ignorarlos, y el día que llega el importante también lo ignora. Se llama **fatiga de alertas**. Por eso quitar ruido es la primera tarea de AIOps, y por eso es peligroso quitarlo sin medir: si borras de más, desaparece el aviso que importaba.

## Comprueba que lo entendiste

1. ¿Por qué un fallo en `database` genera alertas en `gateway`?
2. Una alerta se repite 40 veces seguidas. ¿Cuántos episodios son?
3. ¿Qué riesgo tiene silenciar todas las alertas de CPU?

<details>
<summary>Ver respuestas</summary>

1. Porque `gateway` depende de `api` y `api` depende de `database`: el fallo se propaga.
2. Uno, siempre que no haya una pausa larga entre repeticiones.
3. Que una de ellas sea el primer síntoma de un incidente real y nadie la vea.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Semana 01 — Qué es AIOps](../README.md) | [Qué es AIOps →](02-que-es-aiops.md) |
