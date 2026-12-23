# Seguridad de contenedores

Una plataforma AIOps ve los datos de todos los sistemas y, más adelante, podrá actuar sobre ellos. Si alguien la toma, lo tiene todo. Por eso la seguridad empieza en su primer contenedor.

## La pregunta correcta

No es «¿pueden entrar?», sino **«si entran, ¿hasta dónde llegan?»**. Ningún programa está libre de fallos. Lo que decides tú es el tamaño del daño.

Ese es el principio de **mínimo privilegio**: cada pieza tiene solo los permisos que necesita para su trabajo.

## Cinco defensas para `centinela`

| Defensa | En `compose.yaml` o Dockerfile | Qué le quita a un atacante |
|---|---|---|
| Usuario sin privilegios | `USER app` | Ser root dentro del contenedor |
| Sin capacidades | `cap_drop: [ALL]` | Los permisos especiales del kernel |
| Sin escalada | `no-new-privileges:true` | Ganar permisos ejecutando otro programa |
| Archivos de solo lectura | `read_only: true` | Guardar herramientas o cambiar el código |
| Red interna | `internal: true` | Descargar programas y enviar datos fuera |

Cada una falla de forma distinta; por eso se ponen todas. Esto se llama **defensa en profundidad**.

### Root dentro y root fuera

En una instalación normal de Docker, el usuario 0 del contenedor es el mismo usuario 0 del equipo. Si un contenedor root escapa del aislamiento, escapa como administrador. Con `USER app`, escaparía como un usuario que no puede casi nada.

### No todo se puede cerrar igual

PostgreSQL arranca como root, prepara su carpeta de datos y luego cambia a un usuario propio. Con `cap_drop: [ALL]` ese arranque puede fallar. Para él usamos `no-new-privileges`, la red interna y no publicar el puerto. Una defensa que rompe el servicio acaba desactivada: se prueba antes de exigirla.

## La cadena de suministro

Tu imagen contiene código que no escribiste: Ubuntu, Python, `psycopg`. Un atacante puede entrar por ahí. Las defensas de este bootcamp:

- **Versiones exactas** y `uv.lock`, que guarda la huella de cada paquete. Si el contenido cambia, `uv` se niega a instalarlo.
- **Esperar 7 días** antes de usar una versión nueva. Muchos paquetes comprometidos se detectan y se retiran en ese plazo.
- **Imágenes oficiales** o construidas por ti.
- **Analizar la imagen** en busca de vulnerabilidades conocidas.

## Leer un análisis sin entrar en pánico

Una vulnerabilidad pública lleva un identificador **CVE**. Un analizador compara lo que hay en tu imagen con la lista de CVE conocidos. Encontrará muchos: al analizar la imagen de esta semana salieron 110.

Se decide con tres preguntas, en este orden:

1. **¿Hay versión corregida?** Si la hay, actualizar suele ser más barato que discutir.
2. **¿Me afecta?** El fallo puede estar en una función que no usas.
3. **¿Qué ganaría quien lo aproveche?** Las cinco defensas de arriba reducen la respuesta.

¿Te suena? Es el problema de la semana 01: muchas alertas, pocas importantes. Lo que decidas ignorar se anota **con motivo y fecha de revisión**.

## Lo que queda pendiente

Decir qué no está resuelto también es seguridad:

- El usuario `centinela` es **superusuario** de PostgreSQL, porque es el que crea la imagen oficial.
- La contraseña viaja como variable de entorno.
- La conexión con PostgreSQL no va cifrada. Dentro de una red interna de un solo equipo es aceptable; entre equipos, no.

## Comprueba que lo entendiste

1. ¿Qué defensa impide que un atacante envíe tus alertas a su servidor?
2. Ya usas `USER app`. ¿Para qué añadir `no-new-privileges`?
3. Un análisis muestra un CVE grave en una función que no usas y hay parche. ¿Qué haces?

<details>
<summary>Respuestas</summary>

1. La red interna: no hay camino a internet desde el contenedor.
2. Para que ese usuario no pueda ganar permisos ejecutando un programa que los eleva. Son defensas distintas.
3. Aplicar el parche cuando sea posible. Si no puedes todavía, anotas por qué no te afecta y cuándo lo revisas.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Compose, salud y límites](04-compose-y-salud.md) | [Práctica 1: tu primer contenedor →](../2-practicas/01-primer-contenedor.md) |
