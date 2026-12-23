# Glosario de la semana 03

| Término | Qué significa | Ejemplo |
|---|---|---|
| **API** | Operaciones que un programa ofrece a otros | `POST /loans` |
| **Checksum** | Resumen de un archivo que cambia si cambia su contenido | SHA-256 de `001_...sql` |
| **Condición de carrera** | Fallo que depende del orden en que llegan las peticiones | Dos préstamos de un ejemplar |
| **Defensa en profundidad** | Varias barreras por si falla una | Parámetros y permisos |
| **Fixture** | Lo que pytest prepara antes de una prueba | `client` |
| **Frontera de confianza** | Línea entre lo que controlas y lo que no | El cuerpo de una petición |
| **Idempotente** | Repetirlo deja el mismo resultado | `GET /loans/1` |
| **Inyección SQL** | Un dato que se ejecuta como parte de la consulta | `x' OR '1'='1` |
| **Migración** | Archivo que lleva la base de datos a la versión siguiente | `002_add_due_on_to_loans.sql` |
| **Mínimo privilegio** | Dar solo los permisos necesarios | `service_app` no puede borrar |
| **Parámetro** | Valor que viaja separado del texto de la consulta | `%s` |
| **Pool** | Conexiones abiertas que se reutilizan | Hasta 5 por servicio |
| **Rol** | Usuario de PostgreSQL | `service_owner` |
| **Transacción** | Cambios que se guardan todos o ninguno | Restar un ejemplar y crear el préstamo |

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Enlaces de la semana 03](../4-recursos/webgrafia/README.md) | [Rúbrica de la semana 03 →](../rubrica-evaluacion.md) |
