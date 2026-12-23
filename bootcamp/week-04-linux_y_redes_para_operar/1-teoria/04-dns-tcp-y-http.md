# DNS, TCP y HTTP

«No conecta» puede significar cinco cosas distintas, y cada una la arregla otra persona. El mensaje de error dice en qué paso se rompió, si sabes leerlo.

## Los pasos de una petición

![Pasos de una petición y error característico de cada uno](../0-assets/03-request.svg)

1. **DNS** convierte el nombre en una dirección IP.
2. **TCP** abre la conexión con esa IP y un **puerto**. El cliente envía `SYN`, el servidor responde `SYN-ACK` y el cliente confirma con `ACK`.
3. **TLS** cifra la conexión, si la dirección empieza por `https`.
4. **HTTP** envía la petición y recibe la respuesta.

## Cada error señala un paso

| Mensaje | Paso | Qué ocurrió |
|---|---|---|
| `Could not resolve host` | DNS | El nombre no existe o el servidor DNS no contesta |
| `Connection refused` | TCP | La máquina respondió: en ese puerto no escucha nadie |
| `Connection timed out` | TCP | Silencio: un cortafuegos, una IP equivocada o una cola llena |
| `503`, `500` | HTTP | Red correcta. Responde el programa, y dice que falla |

Son los mensajes del sistema operativo. `curl` resume el segundo como `Failed to connect`; con `-v` muestra el original.

**Rechazado y sin respuesta son diagnósticos opuestos.** Un rechazo llega en milisegundos y demuestra que la máquina está viva. El silencio obliga a esperar todo el plazo y no demuestra nada.

## Dónde se va el tiempo

`curl` mide cada paso. Medida real contra una web pública, en segundos **desde el inicio**:

```text
dns=0.005 tcp=0.007 tls=0.029 first=0.098 total=0.099
```

Son acumulados, así que se restan. Entre terminar TLS (0.029) y el primer byte (0.098) pasaron 69 milésimas: la mayor parte del tiempo se fue en enviar la petición y esperar la respuesta, no en conectar.

## Puertos y sockets

Un **socket** es un extremo de una conexión. `ss` los muestra:

| Orden | Qué muestra |
|---|---|
| `ss -ltn` | Puertos en escucha (`-l`), TCP (`-t`), con números (`-n`) |
| `ss -tn` | Conexiones abiertas |

En un puerto en escucha, `Send-Q` es el tamaño máximo de la cola de conexiones que esperan a que el programa las acepte, y `Recv-Q`, cuántas hay ahora. Si `Recv-Q` alcanza a `Send-Q`, el programa no da abasto y los clientes nuevos se quedan sin respuesta: la saturación de la red vista desde el servidor.

## Siempre con plazo

Una conexión sin límite de tiempo puede esperar minutos. Si cada petición de tu servicio espera a otro que no contesta, pronto todas estarán esperando: el fallo ajeno se vuelve tuyo. Toda llamada de red lleva un plazo, como el `timeout` de dos segundos que ya usa tu servicio con PostgreSQL.

## Seguridad: lo que escucha, se puede atacar

Cada puerto abierto es una puerta. El conjunto se llama **superficie de ataque**. La dirección en la que escucha un programa decide quién llega:

| Dirección | Quién puede conectar |
|---|---|
| `127.0.0.1` | Solo la propia máquina. En un contenedor, solo ese contenedor |
| `0.0.0.0` | Cualquiera que tenga ruta hasta ella |

Tu servicio escucha en `0.0.0.0` **dentro** de su contenedor, porque si no Docker no podría llegar. Quien limita el acceso es `"127.0.0.1:8000:8000"` en Compose. Sin esa IP delante, Docker publica el puerto en todas las interfaces de tu equipo.

DNS también filtra información: aunque una conexión se bloquee, la consulta del nombre puede salir. Es una vía conocida para sacar datos, y por eso interesa saber qué nombres pide cada servicio.

## Comprueba que lo entendiste

1. `Connection refused` al llamar a PostgreSQL. ¿Falla la red?
2. El cliente agota el plazo y `ss -ltn` muestra `Recv-Q` igual o mayor que `Send-Q`. ¿Qué ocurre?
3. ¿Qué cambia si publicas `"8000:8000"` en lugar de `"127.0.0.1:8000:8000"`?

<details>
<summary>Respuestas</summary>

1. No. La máquina respondió. PostgreSQL no está escuchando en ese puerto: está apagado o usa otro.
2. La cola de conexiones está llena: el programa escucha, pero no las acepta.
3. El puerto queda abierto en todas las interfaces de tu equipo, también para otras máquinas de la red.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← El método USE](03-metodo-use.md) | [cgroups: el límite de cada contenedor →](05-cgroups-y-limites.md) |
