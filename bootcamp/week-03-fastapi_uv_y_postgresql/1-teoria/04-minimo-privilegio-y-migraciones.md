# Mínimo privilegio y migraciones

En la semana 02 `centinela` entraba a PostgreSQL como administrador. Podía borrar cualquier tabla de cualquier base de datos, y solo necesitaba guardar episodios. Esta semana se corrige.

## Un usuario para cada trabajo

En PostgreSQL un usuario se llama **rol**. Cada rol recibe permisos con `GRANT` y los pierde con `REVOKE`.

![Tres usuarios: el administrador y el propietario trabajan unos segundos; el del servicio está siempre encendido y es el que menos puede](../0-assets/03-usuarios-y-permisos.svg)

| Rol | Quién lo usa | Qué puede |
|---|---|---|
| `centinela` | `db-roles`, unos segundos | Todo: es el administrador |
| `service_owner` | `migrate`, unos segundos | Crear y cambiar las tablas del servicio |
| `service_app` | `service`, siempre | Leer, insertar y actualizar dos columnas |
| `centinela_app` | `centinela`, en cada ejecución | Leer, insertar y actualizar los episodios |

El proceso más expuesto, el que recibe peticiones, es el que menos puede.

```sql
GRANT SELECT, UPDATE (available) ON books TO service_app;
GRANT SELECT, INSERT, UPDATE (returned_at) ON loans TO service_app;
```

`UPDATE (available)` limita el permiso a una columna: el servicio cambia las existencias, pero no el título.

**¿Impacto?** Supón que se te escapa una inyección SQL y alguien envía `DELETE FROM loans`. PostgreSQL responde `permission denied for table loans`. El fallo sigue ahí y hay que corregirlo, pero los datos también. Eso es **defensa en profundidad**: una segunda barrera para cuando falla la primera.

El permiso no lo cubre todo: `service_app` puede leer todos los préstamos. Contra la lectura, la defensa sigue siendo usar parámetros.

## Por qué hacen falta las migraciones

`CREATE TABLE IF NOT EXISTS` sirve la primera vez. Si después añades una columna al archivo, no pasa nada: la tabla ya existe. Borrarla para crearla de nuevo pierde los datos.

Una **migración** es un archivo SQL numerado que lleva la base de datos de una versión a la siguiente:

```text
migrations/
├── 001_create_books_and_loans.sql
└── 002_add_due_on_to_loans.sql
```

La tabla `schema_migrations` recuerda cuáles se aplicaron. `migrate.py` ejecuta solo las que faltan, en orden y dentro de una transacción.

**¿Para qué?** Para que tu equipo, las pruebas y producción tengan las mismas tablas por el mismo camino.

## Una migración aplicada no se edita

Si cambias `001` después de aplicarla, tu base de datos y la de los demás serán distintas sin que nadie lo note. Por eso `migrate.py` guarda el **checksum** de cada archivo, un resumen que cambia si cambia una sola letra. Si no coincide, se detiene. Los errores se corrigen con una migración nueva.

## Añadir una columna obligatoria sin perder datos

Los préstamos anteriores no tienen fecha de devolución. Si creas la columna como `NOT NULL`, PostgreSQL la rechaza. Se hace en tres pasos:

1. Crear la columna permitiendo vacíos.
2. Rellenar las filas que ya existen.
3. Hacerla obligatoria.

En una tabla de millones de filas, el paso 2 se hace por partes, porque bloquea lo que toca. Un cambio de este tipo es una causa frecuente de incidentes: en la semana 22 relacionarás cada incidente con los cambios anteriores.

## La base de datos se documenta sola

Cada tabla y columna lleva `COMMENT ON` con lo que guarda, su unidad y sus valores permitidos. Una prueba falla si falta alguno. Quien investiga un incidente de madrugada lo lee con `\d+ loans` sin buscar otro documento.
## Comprueba que lo entendiste

1. ¿Por qué el servicio no usa `service_owner`, si es el dueño de sus tablas?
2. Los permisos impiden borrar. ¿Se puede dejar entonces una consulta vulnerable a inyección?
3. Te equivocaste en `002` y ya se aplicó. ¿Qué haces?

<details>
<summary>Respuestas</summary>

1. Porque podría borrarlas o cambiarlas. El servicio no lo necesita y es el proceso más expuesto.
2. No. `service_app` puede leer todos los préstamos, así que la inyección aún filtra datos.
3. Crear `003` con la corrección. Editar `002` haría que `migrate.py` se detuviera al ver otro checksum.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← SQL y transacciones](03-sql-y-transacciones.md) | [Pruebas y salud del servicio →](05-pruebas-y-salud.md) |
