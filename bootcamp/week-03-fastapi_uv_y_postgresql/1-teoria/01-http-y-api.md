# HTTP y API

Hasta ahora `centinela` leía un archivo. Los sistemas que vas a operar funcionan de otra forma: están siempre encendidos y responden peticiones. Esta semana construyes uno.

## Qué es una API

Una **API** es la lista de operaciones que un programa ofrece a otros. **HTTP** es el protocolo con el que se piden: el **cliente** envía una petición y el **servidor** devuelve una respuesta.

**¿Para qué?** Para que otro programa use tus datos sin conocer tus tablas ni tu lenguaje.
**¿Impacto?** La API es un contrato. Si cambias un nombre, se rompen todos los que la usan.

Una petición tiene cuatro partes:

| Parte | Ejemplo | Qué indica |
|---|---|---|
| Método | `POST` | Qué quieres hacer |
| Ruta | `/loans` | Sobre qué recurso |
| Cabeceras | `Content-Type: application/json` | Datos sobre la petición |
| Cuerpo | `{"book_id": 1, "member_code": "AB-1234"}` | El contenido, si lo hay |

Un **recurso** es una cosa con dirección propia: `/loans` son todos los préstamos y `/loans/1` es uno. **JSON** es el formato de texto con el que viajan los datos.

## Métodos

| Método | Uso | ¿Repetirlo cambia algo más? |
|---|---|---|
| `GET` | Leer | No |
| `POST` | Crear o ejecutar una acción | Sí: dos `POST` crean dos préstamos |
| `PUT` | Reemplazar entero | No |
| `DELETE` | Borrar | No |

Una operación es **idempotente** cuando repetirla deja el mismo resultado que hacerla una vez. Ya lo viste al guardar los episodios dos veces sin duplicarlos. En operación importa porque los clientes reintentan: si la red falla después de un `POST`, quien llama no sabe si el préstamo se creó.

## Códigos de estado

La primera cifra dice de quién es el problema:

| Código | Significado | En nuestra API |
|---|---|---|
| `200` | Correcto | Consultar un préstamo |
| `201` | Creado | Prestar un libro |
| `404` | No existe | Pedir el préstamo 999 |
| `409` | Choca con el estado actual | No quedan ejemplares |
| `422` | Los datos no son válidos | Un código de socio mal escrito |
| `500` | Fallo del programa | Un error que nadie previó |
| `503` | No disponible por ahora | La base de datos no responde |

![Camino de una petición y los códigos que puede devolver cada etapa](../0-assets/01-camino-de-una-peticion.svg)

**¿Impacto en AIOps?** Los `4xx` son errores de quien llama y los `5xx` son tuyos. En la semana 05 medirás la tasa de errores. Si respondes `500` cuando no quedan ejemplares, tu monitoreo dirá que el servicio está roto en cada éxito de ventas.

## FastAPI y uvicorn

- **FastAPI** es la biblioteca de Python con la que escribes la API: une una ruta con una función.
- **uvicorn** es el servidor: escucha en un puerto, recibe la petición y llama a FastAPI.

```python
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
```

La línea con `@` es un **decorador**: registra la función de debajo para `GET /health`. FastAPI convierte el diccionario en JSON.

## Seguridad: qué muestras cuando fallas

Un mensaje de error detallado ayuda a quien ataca: nombres de tablas, versiones, rutas de archivos. La regla es dar **el detalle al log y lo justo al cliente**.

| Mal | Bien |
|---|---|
| `relation "loans" does not exist at 192.168.112.2` | `Servicio no disponible` |

Nuestra API no tiene autenticación: cualquiera que llegue al puerto puede usarla. Por eso se publica solo en `127.0.0.1`, que es tu propio equipo. Es un riesgo aceptado de laboratorio, y en el informe del proyecto lo escribirás como tal.
## Comprueba que lo entendiste

1. ¿Qué código devuelves si alguien pide un libro sin ejemplares: 404, 409 o 500?
2. Un cliente envía un `POST`, la red se corta y no recibe respuesta. ¿Puede repetirlo sin riesgo?
3. ¿Por qué un `500` no debe incluir el mensaje de PostgreSQL?

<details>
<summary>Respuestas</summary>

1. `409`. El libro existe y el programa funciona; es el estado actual el que no permite prestarlo.
2. No. `POST` no es idempotente: si el primero llegó, el segundo crea otro préstamo.
3. Porque revela nombres de tablas y servidores. Ese detalle va al log, donde lo lee quien opera.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Semana 03 — Servicio FastAPI con uv y PostgreSQL](../README.md) | [Validación y configuración →](02-validacion-y-configuracion.md) |
