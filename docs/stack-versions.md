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
| FastAPI | 0.168.0 | 2026-12-11 | 03 | [PyPI](https://pypi.org/project/fastapi/) |
| uvicorn | 0.56.0 | 2026-12-07 | 03 | [PyPI](https://pypi.org/project/uvicorn/) |
| Pydantic | 2.14.3 | 2026-11-05 | 03 | [PyPI](https://pypi.org/project/pydantic/) |
| pydantic-settings | 2.16.3 | 2026-11-13 | 03 | [PyPI](https://pypi.org/project/pydantic-settings/) |
| psycopg-pool | 3.3.3 | 2026-09-22 | 03 | [PyPI](https://pypi.org/project/psycopg-pool/) |
| pytest | 9.1.1 | 2026-06-19 | 03 | [PyPI](https://pypi.org/project/pytest/) |
| HTTPX | 0.28.1 | 2024-12-06 | 03 | [PyPI](https://pypi.org/project/httpx/) |
| Ruff | 0.17.6 | 2026-11-19 | 03 | [PyPI](https://pypi.org/project/ruff/) |

Las herramientas de `toolbox` (semana 04) son paquetes de Ubuntu 24.04: `apt` instala la versión vigente de esa edición.

Revisado el 2026-12-23. Las piezas de cada semana se añaden al publicarla.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Autograding](autograding.md) | [Temario detallado →](temario.md) |
