# Compose, salud y límites

Arrancar dos contenedores a mano exige recordar redes, volúmenes, variables y orden. **Docker Compose** lo describe todo en un archivo, `compose.yaml`, y lo levanta con una orden.

**¿Para qué?** Para que el sistema completo esté escrito y versionado.

**¿Impacto?** Quien llega nuevo al equipo levanta el laboratorio en un minuto y obtiene lo mismo que tú.

## Las órdenes básicas

| Orden | Qué hace |
|---|---|
| `docker compose up -d` | Crea y arranca todo en segundo plano |
| `docker compose ps -a` | Muestra el estado, también de lo que ya terminó |
| `docker compose logs SERVICIO` | Muestra lo que escribió un servicio |
| `docker compose exec SERVICIO ORDEN` | Ejecuta algo en un contenedor **ya en marcha** |
| `docker compose run --rm SERVICIO` | Crea un contenedor nuevo para una tarea y lo borra al acabar |
| `docker compose down` | Borra contenedores y red; **conserva** los volúmenes |

## Arrancado no es lo mismo que listo

PostgreSQL tarda unos segundos en aceptar conexiones. Si `centinela` arranca antes, falla.

Un **healthcheck** es una pregunta que Docker repite dentro del contenedor: «¿ya puedes atender?». Según la respuesta, el servicio está `starting`, `healthy` o `unhealthy`.

```yaml
healthcheck:
  test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "centinela", "-d", "centinela"]
  interval: 5s
  timeout: 3s
  retries: 10
```

| Campo | Significado |
|---|---|
| `test` | La orden. Si termina con código 0, está sano |
| `interval` | Cada cuánto se repite |
| `timeout` | Cuánto se espera cada respuesta |
| `retries` | Cuántos fallos seguidos hacen falta para declararlo `unhealthy` |

Con `condition: service_healthy`, Compose no arranca `centinela` hasta que PostgreSQL responde.

Un healthcheck es la forma más simple de detección automática, el segundo paso del ciclo que viste en la semana 01. También puede mentir: `pg_isready` dice que PostgreSQL acepta conexiones, no que tus consultas funcionen.

## Límites de memoria

Sin límite, un contenedor con una fuga de memoria deja sin ella a todo el equipo. Con `mem_limit`, el daño se queda dentro: el kernel mata un proceso del contenedor y este suele terminar con código **137**.

El límite también es una medida de seguridad: un servicio atacado no puede tumbar a sus vecinos agotando la memoria.

¿Cómo se elige? Mide el uso normal con `docker stats` y deja margen. PostgreSQL usa unos 24 MiB en reposo en este laboratorio; con 512 tiene sitio para trabajar.

## Repetir sin duplicar

Una tarea que se puede ejecutar varias veces con el mismo resultado final es **idempotente**. En operaciones importa porque todo se reintenta: se corta la red, se reinicia el equipo, alguien pulsa dos veces.

PostgreSQL lo facilita con una clave primaria y `ON CONFLICT`: si la fila ya existe, se actualiza en lugar de crear otra.

## Comprueba que lo entendiste

1. ¿Qué diferencia hay entre `exec` y `run`?
2. Un contenedor termina con 137. ¿Qué dos causas miras primero?
3. ¿Se pierden los datos con `docker compose down`?

<details>
<summary>Respuestas</summary>

1. `exec` entra en un contenedor en marcha; `run` crea uno nuevo.
2. Que superara su límite de memoria y que lo mataran por no atender la orden de parar.
3. No, si están en un volumen. Se perderían añadiendo `--volumes`.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Redes, volúmenes y secretos](03-redes-volumenes-y-secretos.md) | [Seguridad de contenedores →](05-seguridad-de-contenedores.md) |
