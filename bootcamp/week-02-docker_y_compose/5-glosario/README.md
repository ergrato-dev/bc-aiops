# Glosario de la semana 02

| Término | Qué significa | Ejemplo |
|---|---|---|
| **Cadena de suministro** | Todo el código ajeno del que depende el tuyo | Ubuntu, Python y `psycopg` |
| **Capa** | Conjunto de cambios de archivos que añade una instrucción | La de `uv sync`, con Python |
| **Capability** | Permiso especial del kernel que se puede quitar por separado | Cambiar la red |
| **Contenedor** | Proceso aislado creado desde una imagen | `centinela` guardando incidentes |
| **CVE** | Identificador público de una vulnerabilidad | CVE-2026-119170 |
| **Defensa en profundidad** | Varias barreras que fallan de forma distinta | Sin root, sin capacidades y sin internet |
| **Healthcheck** | Pregunta repetida que dice si un servicio puede atender | `pg_isready` |
| **Idempotente** | Que se puede repetir con el mismo resultado final | Cargar dos veces y seguir con 5 incidentes |
| **Imagen** | Paquete de solo lectura con archivos y una orden de arranque | `centinela:0.1.0` |
| **Inyección SQL** | Ataque que cuela órdenes SQL dentro de un dato | Un nombre de servicio con `DROP TABLE` |
| **Kernel** | Parte del sistema que reparte CPU, memoria y disco | El de tu equipo, compartido por todos los contenedores |
| **Mínimo privilegio** | Dar solo los permisos necesarios | Montar `alerts.csv` y no toda la carpeta |
| **OOM** | Falta de memoria que obliga al kernel a matar un proceso | Código 137 con `OOMKilled=true` |
| **Registro** | Servidor de donde se descargan imágenes | Docker Hub |
| **Volumen** | Almacén de datos que sobrevive al contenedor | `postgres-data` |

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Enlaces de la semana 02](../4-recursos/webgrafia/README.md) | [Rúbrica de la semana 02 →](../rubrica-evaluacion.md) |
