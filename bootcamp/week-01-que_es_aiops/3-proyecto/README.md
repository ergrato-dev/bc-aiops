# Proyecto de la semana 01: primer resumen de incidentes

Construyes la primera versión de `centinela` para tu dominio: lee las alertas de un día y entrega una lista corta de incidentes, sin falsas alarmas y con su origen probable. **Tiempo:** 4 h.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Punto de partida

En `starter/` tienes cinco archivos:

| Archivo | ¿Lo modificas? | Qué es |
|---|:--:|---|
| `generate_alerts.py` | No | Genera los datos de tu dominio |
| `evaluate.py` | No | Puntúa tu resultado |
| `dominio.json` | Sí | La ficha de tu dominio |
| `centinela.py` | Sí | Tu programa, con tres `TODO` |
| `informe.md` | Sí | Tus decisiones |

## Paso 1. Crear tu proyecto

En los comandos, cambia `gimnasio` por el slug que te asignó el instructor. Si estudias por tu cuenta, elige uno en minúsculas y sin tildes.

```bash
mkdir ~/aiops-gimnasio
cd ~/aiops-gimnasio
uv init --bare --python 3.14.10 --name aiops-gimnasio
uv python pin 3.14.10
cp ~/bc-aiops/bootcamp/week-01-que_es_aiops/3-proyecto/starter/* .
cp ~/aiops-biblioteca/{read_alerts,deduplicate,group}.py ~/aiops-biblioteca/.gitignore .
git init -b main
```

Los tres programas de las prácticas sirven sin cambios: no mencionan la biblioteca en ningún sitio.

Edita `dominio.json`. Los campos están explicados en el [hilo conductor](../../../docs/proyecto-hilo-conductor.md#tu-servicio).

## Paso 2. Generar tus datos

```bash
uv run generate_alerts.py gimnasio
```

Tu número de alertas será distinto al de las prácticas. No edites los archivos de `data/`.

## Paso 3. Ejecutar el punto de partida

```bash
uv run centinela.py
uv run evaluate.py
```

`evaluate.py` muestra cuatro líneas. Verás incidentes falsos: es lo que vas a corregir.

> [!IMPORTANT]
> `centinela.py` no puede leer `data/truth.csv`. Una comprobación lo ejecuta sin ese archivo.

## Paso 4. Quitar las falsas alarmas (`TODO 1`)

Mira en tus datos cuántas veces se repite cada alerta crítica:

```bash
grep critical data/alerts.csv | cut -d, -f2,3 | sort | uniq -c
```

Elige `MIN_REPEATS` y cambia `is_incident` para que exija esa cantidad en el campo `count` del episodio crítico. Un valor muy bajo deja pasar falsas alarmas; uno muy alto retrasa el aviso.

## Paso 5. Acertar el origen (`TODO 2`)

El primer miembro del grupo puede ser ruido que llegó antes, como viste a las 18:42 en la práctica 4. Elige como origen la primera alerta crítica que cumpla tu regla. `started_at` debe ser la hora de ese origen.

## Paso 6. Completar la ficha (`TODO 3`)

Cada incidente de `incidents.json` debe quedar así:

```json
{
  "id": "C-001",
  "started_at": "2026-03-02T02:43:00+00:00",
  "root_candidate": { "service": "biblioteca-database", "name": "ConnectionsExhausted" },
  "ended_at": "2026-03-02T03:22:00+00:00",
  "alert_count": 140,
  "services": ["biblioteca-api", "biblioteca-database", "biblioteca-gateway"]
}
```

- `ended_at`: el `last_seen` más tardío del grupo.
- `alert_count`: la suma de los `count` del grupo.
- `services`: los servicios del grupo, ordenados y sin repetir. `sorted(set(...))` hace las dos cosas.

## Paso 7. Escribir el informe

Completa `informe.md` y borra las instrucciones entre `<!--` y `-->`. Pega la salida de `evaluate.py` y responde con ejemplos de **tus** datos, en al menos 120 palabras.

## Requisitos verificables

1. `dominio.json` tiene tu slug, tu recurso y tu operación, y no usa el dominio de los ejemplos
2. `data/alerts.csv` es el día que corresponde a tu slug, sin cambios
3. `centinela.py` encuentra los 5 incidentes reales
4. `centinela.py` no propone ningún incidente falso
5. El origen probable coincide con el real en los 5 incidentes
6. Cada incidente incluye fin, número de alertas y servicios afectados
7. `centinela.py` funciona sin `data/truth.csv`: no mira las respuestas
8. `informe.md` tiene tus respuestas en lugar de las instrucciones

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-gimnasio ./scripts/verificar-semana.sh 01
```

## Entregar

```bash
cd ~/aiops-gimnasio
git add .
git commit -m "feat: complete week 01"
git tag week-01
```

## Si quieres ir más lejos

Escribe un segundo generador con dos incidentes que empiecen con 5 minutos de diferencia. ¿Qué hace tu agrupador? Anota qué dato te haría falta para separarlos.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Práctica 5: medir](../2-practicas/05-medir.md) | [Libros gratuitos de la semana 01 →](../4-recursos/ebooks-free/README.md) |
