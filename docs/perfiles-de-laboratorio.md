# Perfiles de laboratorio

Un perfil es un grupo de servicios que Compose levanta junto. ¿Para qué? Nunca necesitas todo encendido a la vez, y así el laboratorio cabe en 16 GB de RAM.

La tabla crece con cada semana publicada. La memoria es la medida con `docker stats` en el equipo de autoría, con el laboratorio en reposo.

| Desde | Perfil | Servicios | RAM medida |
|:--:|---|---|---|
| 01 | Ninguno | Solo Python | — |
| 02 | Ninguno | PostgreSQL; `centinela` termina al acabar su tarea | 24 MiB |
| 03 | Ninguno | PostgreSQL y `service`; `db-roles`, `migrate`, `centinela` y `test` terminan al acabar | 90 MiB |
| 04 | Ninguno | Los de la semana 03 y `host-collector` | 155 MiB |
| 04 | `lab` | `toolbox` y, en el proyecto, `fault`: hasta 256 MiB cada uno mientras dura la prueba | 2 MiB en reposo |

## Liberar memoria y disco

Desde la carpeta del laboratorio, detén los servicios. Los datos se conservan:

```bash
docker compose down
```

Mira cuánto disco usa Docker:

```bash
docker system df
```

Borra las capas de construcción que ya no se usan. No toca tus datos:

```bash
docker builder prune
```

> [!CAUTION]
> `docker compose down --volumes` y `docker volume prune` borran bases de datos sin posibilidad de recuperarlas. Úsalos solo cuando una práctica lo pida.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Proyecto hilo conductor](proyecto-hilo-conductor.md) | [Autograding →](autograding.md) |
