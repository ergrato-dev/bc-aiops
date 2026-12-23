# Versiones del stack

¿Por qué versiones exactas? Con una etiqueta móvil, el mismo comando instala hoy una cosa y mañana otra: las salidas del material dejan de coincidir y un paquete comprometido puede entrar sin que lo notes.

**Regla:** versión exacta, anterior a la última publicada y con 7 días o más en el momento de fijarla.

| Pieza | Versión | Publicada | Desde | Fuente |
|---|---|:--:|:--:|---|
| uv | 0.13.14 | 2026-12-10 | 01 | [GitHub](https://github.com/astral-sh/uv/releases) |
| Python | 3.14.10 | — | 01 | Instalado por uv |
| Ubuntu (imagen base) | `noble-20261120.1` | 2026-12-03 | 02 | [Docker Hub](https://hub.docker.com/_/ubuntu) |
| PostgreSQL | `18.6-trixie` | 2026-11-06 | 02 | [Docker Hub](https://hub.docker.com/_/postgres) |
| psycopg | 3.3.9 | 2026-11-12 | 02 | [PyPI](https://pypi.org/project/psycopg/) |
| Grype | v0.122.1 | 2026-11-18 | 02 | [GitHub](https://github.com/anchore/grype/releases) |

Revisado el 2026-12-23. Las piezas de cada semana se añaden al publicarla.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Autograding](autograding.md) | [Temario detallado →](temario.md) |
