# Proyecto hilo conductor

Durante las 43 semanas trabajas en un único proyecto con dos piezas.

![Tu servicio emite señales, centinela las convierte en incidentes y propuestas, y una persona decide](assets/hilo-conductor.svg)

## Tu servicio

Una API con base de datos PostgreSQL. Nace en la semana 03 y es el sistema que operas: lo mides, lo cargas y lo rompes a propósito.

El instructor te asigna un **dominio**. Lo describes en `dominio.json`, en la raíz de tu proyecto:

```json
{
  "slug": "biblioteca",
  "resource": "loans",
  "operation": "create_loan"
}
```

| Campo | Qué guarda | Ejemplo |
|---|---|---|
| `slug` | Nombre corto, en minúsculas y sin tildes | `biblioteca` |
| `resource` | Lo que gestiona tu API, en inglés y en plural | `loans` (préstamos) |
| `operation` | La operación crítica de tu negocio, en inglés | `create_loan` |

Las prácticas usan `biblioteca`, que no se asigna a nadie. Si estudias por tu cuenta, elige un dominio que conozcas bien.

## `centinela`

Tu plataforma AIOps. Observa tu servicio y gana una capacidad en cada fase:

| Fase | Capacidad nueva |
|---|---|
| 1 | Resume alertas en incidentes |
| 2 | Recibe métricas, logs y trazas y las guarda limpias |
| 3 | Detecta anomalías y pronostica |
| 4 | Correlaciona alertas y ordena causas probables |
| 5 | Investiga con un agente que cita su evidencia |
| 6 | Corrige fallos conocidos con límites y vuelta atrás |
| 7 | Versiona, prueba y vigila sus propios modelos |
| 8 | Escala, se vigila a sí misma y rinde cuentas |

## Tu repositorio

Tu proyecto vive en una carpeta tuya, fuera del bootcamp: `~/aiops-<slug>`, por ejemplo `~/aiops-gimnasio`. Es un repositorio de Git que crece cada semana. En cada `3-proyecto/starter/` encuentras solo los archivos nuevos: los copias a tu carpeta y completas lo marcado con `TODO`.

Al terminar una semana, guarda el resultado y ponle una etiqueta, así puedes volver a ese punto:

```bash
cd ~/aiops-gimnasio
git add .
git commit -m "feat: complete week 01"
git tag week-01
```

## Integridad

Tus datos dependen de tu slug: copiar los resultados de otro dominio no pasa las comprobaciones. Puedes comentar ideas con otras personas, pero tienes que poder explicar cada línea que entregas.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Preparar el entorno](setup-entorno.md) | [Perfiles de laboratorio →](perfiles-de-laboratorio.md) |
