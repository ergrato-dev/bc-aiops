# Semana 03 — Servicio FastAPI con uv y PostgreSQL

> Para vigilar un sistema hace falta un sistema. Esta semana construyes el servicio que operarás durante todo el bootcamp y te aseguras de que un fallo, o un intruso, haga el menor daño posible.

## Objetivos

Al terminar eres capaz de:

- Diseñar una API HTTP que responde el código correcto en cada caso.
- Rechazar datos no válidos antes de que lleguen a tu lógica.
- Escribir consultas a prueba de inyección SQL y de peticiones simultáneas.
- Dar a cada proceso un usuario de base de datos con los permisos mínimos.
- Cambiar tablas con datos dentro sin perderlos.
- Probar de forma automática lo que el servicio debe hacer y lo que no debe poder hacer.

## Prerrequisitos

- [Semana 02](../week-02-docker_y_compose/README.md) terminada: partes de su `compose.yaml`.
- El puerto 8000 libre en tu equipo.

## Contenidos

| Teoría | Qué aprendes | Tiempo |
|---|---|:--:|
| [HTTP y API](1-teoria/01-http-y-api.md) | Métodos, códigos y qué no mostrar | 30 min |
| [Validación y configuración](1-teoria/02-validacion-y-configuracion.md) | Frontera de confianza y secretos en archivos | 35 min |
| [SQL y transacciones](1-teoria/03-sql-y-transacciones.md) | Inyección, carreras y conexiones | 40 min |
| [Mínimo privilegio y migraciones](1-teoria/04-minimo-privilegio-y-migraciones.md) | Roles y cambios sin pérdida | 40 min |
| [Pruebas y salud](1-teoria/05-pruebas-y-salud.md) | Qué probar y vivo frente a listo | 35 min |

| Práctica | Qué haces | Tiempo |
|---|---|:--:|
| [Tu primera API](2-practicas/01-api-minima.md) | Validas y pierdes datos a propósito | 60 min |
| [Roles y migraciones](2-practicas/02-roles-y-migraciones.md) | Quitas al administrador y versionas tablas | 90 min |
| [Consultas seguras](2-practicas/03-consultas-seguras.md) | Atacas tus consultas y las corriges | 75 min |
| [El servicio con su base de datos](2-practicas/04-servicio-con-base-de-datos.md) | Lo despliegas y tiras PostgreSQL | 75 min |
| [Pruebas que fallan cuando deben](2-practicas/05-pruebas.md) | Automatizas y rompes a propósito | 60 min |

## Tiempo

| Bloque | Duración |
|---|:--:|
| Teoría | 3 h |
| Prácticas | 6 h |
| Proyecto | 4 h |
| Evaluación y repaso | 1 h |
| **Total** | **14 h** |

## Entregables

Los pide el [proyecto de la semana](3-proyecto/README.md):

1. `service/`, con la API, las migraciones y las pruebas de tu dominio.
2. `db/roles.sql` y `compose.yaml`, con un usuario por trabajo y secretos en archivos.
3. `store.py`, que ya no entra como administrador.
4. `informe-03.md`, con tus ataques y los riesgos que quedan.

## Verificación

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-tu-dominio ./scripts/verificar-semana.sh 03
```

Tienen que pasar las 13 comprobaciones. La [rúbrica](rubrica-evaluacion.md) explica cómo se evalúa el resto.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Rúbrica de la semana 02](../week-02-docker_y_compose/rubrica-evaluacion.md) | [HTTP y API →](1-teoria/01-http-y-api.md) |
