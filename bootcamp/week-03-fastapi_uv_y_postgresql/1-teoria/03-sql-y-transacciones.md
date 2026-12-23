# SQL y transacciones

**SQL** es el lenguaje con el que se piden datos a PostgreSQL. En la semana 02 usaste `CREATE TABLE` e `INSERT`. Ahora lo usas desde un servicio que atiende a varias personas a la vez.

## Las órdenes que necesitas

| Orden | Qué hace |
|---|---|
| `SELECT * FROM loans WHERE id = 1` | Lee filas que cumplen una condición |
| `INSERT INTO loans (...) VALUES (...)` | Añade una fila |
| `UPDATE books SET available = 4 WHERE id = 1` | Cambia filas |
| `DELETE FROM loans WHERE id = 1` | Borra filas |

`RETURNING *` al final de una escritura devuelve la fila resultante, sin otra consulta.

> [!CAUTION]
> `UPDATE` y `DELETE` sin `WHERE` afectan a **toda** la tabla.

## Reglas dentro de la base de datos

| Regla | Ejemplo | Qué impide |
|---|---|---|
| `PRIMARY KEY` | `id` | Dos filas con el mismo identificador |
| `REFERENCES` | `book_id` apunta a `books` | Un préstamo de un libro que no existe |
| `NOT NULL` | `member_code` | Un préstamo sin socio |
| `CHECK` | `available >= 0` | Existencias negativas |

**¿Para qué, si la API ya valida?** Porque la API no es la única que escribe: también hay scripts, migraciones y errores. La base de datos es la última defensa.

## Inyección SQL

Esta función pega el valor recibido dentro del texto de la consulta:

```python
connection.execute(f"SELECT * FROM loans WHERE member_code = '{member_code}'")
```

Si alguien envía `x' OR '1'='1`, PostgreSQL recibe:

```sql
SELECT * FROM loans WHERE member_code = 'x' OR '1'='1'
```

`'1'='1'` siempre es verdad, así que devuelve los préstamos de todo el mundo. El dato se convirtió en código. Eso es una **inyección**.

La forma correcta envía el texto y los valores **por separado**:

```python
connection.execute("SELECT * FROM loans WHERE member_code = %s", (member_code,))
```

`%s` marca el lugar de un **parámetro**. No es el formato de cadenas de Python: el valor llega a PostgreSQL como dato y nunca se interpreta como SQL.

Regla de este bootcamp: **ninguna consulta se construye con `f"..."`, `+` ni `.format()`**. `ruff` lo comprueba con la regla `S608`. En la semana 30 verás la misma idea en otro terreno: un texto dentro de un log que intenta dar órdenes a un modelo de lenguaje.

## Transacciones

Prestar un libro son dos cambios: restar un ejemplar y crear el préstamo. Si el programa se detiene entre los dos, el ejemplar desaparece sin préstamo.

Una **transacción** agrupa varias órdenes: se guardan todas o ninguna.

- `COMMIT` confirma los cambios.
- `ROLLBACK` los deshace.

En nuestro servicio lo hace el bloque `with`:

```python
with request.app.state.pool.connection() as connection:
    row = repository.create_loan(connection, ...)
```

Al salir del bloque sin errores, confirma. Si hay una excepción, deshace.

## Dos peticiones a la vez

Queda un ejemplar y llegan dos personas. Con «leer, comprobar y después escribir», las dos leen 1 antes de que ninguna escriba. Es una **condición de carrera**: el resultado depende de quién llega primero.

![A la izquierda, dos préstamos de un solo ejemplar; a la derecha, la segunda petición espera y recibe 409](../0-assets/02-carrera-por-el-ultimo-ejemplar.svg)

La solución es comprobar y restar en la misma orden:

```sql
UPDATE books SET available = available - 1
WHERE id = 1 AND available > 0
RETURNING id;
```

El primer `UPDATE` bloquea la fila hasta que su transacción termina. El segundo espera, vuelve a comprobar `available > 0` y no encuentra nada que cambiar.

**¿Impacto?** Este fallo no aparece al probar a mano, con una sola persona. Aparece en la hora de más tráfico, que es cuando más cuesta.

## Conexiones contadas

Abrir una conexión es caro y PostgreSQL admite un número limitado. Un **pool** mantiene unas pocas abiertas y las presta a cada petición.

Dos límites evitan que un problema crezca:

- `timeout=2`: si no hay conexión libre en 2 s, la petición falla con `503`.
- `statement_timeout=2000`: PostgreSQL cancela una consulta que pasa de 2 s.

Sin ellos, una consulta lenta ocupa todas las conexiones y el servicio entero deja de responder. En la semana 09 provocarás ese incidente.
## Comprueba que lo entendiste

1. ¿Por qué `%s` protege y `f"..."` no?
2. El programa falla después de restar el ejemplar y antes de crear el préstamo. ¿Cuántos ejemplares quedan?
3. ¿Bastaría `CHECK (available >= 0)` para evitar la carrera?

<details>
<summary>Respuestas</summary>

1. Con `%s` el valor viaja aparte y PostgreSQL lo trata como dato. Con `f"..."` se mezcla con el texto de la consulta y puede cambiar su significado.
2. Los mismos que al principio: la transacción no se confirmó y el cambio se deshace.
3. No. Las dos peticiones leen 1 y escriben 0. Nunca hay un valor negativo, pero se prestaron dos ejemplares.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Validación y configuración](02-validacion-y-configuracion.md) | [Mínimo privilegio y migraciones →](04-minimo-privilegio-y-migraciones.md) |
