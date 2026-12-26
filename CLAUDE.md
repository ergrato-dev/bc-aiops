# Guía de autoría — bc-aiops

Fuente única de las convenciones del repositorio. Léela antes de crear o editar contenido.

## Identidad

| Dato | Valor |
|---|---|
| Duración | 43 semanas × 14 h = 602 h |
| Entrada | Python y terminal básicos. Todo lo demás se enseña |
| Laboratorio | Docker Compose, 16 GB de RAM, sin GPU; kind desde la semana 32 |
| Dominio de los ejemplos | `biblioteca`. No se asigna a ningún aprendiz |
| Malla | [bootcamp/README.md](bootcamp/README.md) y [docs/temario.md](docs/temario.md) |

## Reglas no negociables

1. **Español con tuteo, nunca voseo.** Código, identificadores, métricas y nomenclatura técnica en inglés.
2. **Nada se da por sabido.** Cada comando nuevo se explica la primera vez. Cada paso dice en qué carpeta se ejecuta, qué salida se espera y qué hacer si falla.
3. **Las salidas son reales.** Se ejecuta el comando y se copia su resultado. No se inventan salidas, opciones, enlaces ni versiones.
4. **Python con FastAPI y uv; Node.js con pnpm; PostgreSQL como única base de datos.** Siempre con lockfile.
5. **Imágenes propias desde Ubuntu 24.04** (`ubuntu:noble-AAAAMMDD`). El software de terceros usa su imagen oficial.
6. **Versiones exactas**, nunca la etiqueta más reciente, con 7 días o más de publicadas y anteriores a la última. Se anotan en [docs/stack-versions.md](docs/stack-versions.md).
7. **Puertos solo en `127.0.0.1`.** Contenedores propios sin root.
8. **Toda tabla y columna lleva `COMMENT ON`**, y una prueba falla si falta alguno.
9. **Este repositorio no lleva soluciones** ni catálogo de dominios. Las prácticas son guiadas; la solución del proyecto semanal vive en el repositorio privado del instructor.
10. **Ningún entregable obligatorio depende de una API de pago** ni envía telemetría fuera del equipo.
11. **Un modelo siempre se compara con una línea base simple.**
12. **La seguridad va en todas las semanas, no solo en la 30.** Cada una tiene contenido de seguridad propio de su tema, una demostración o prueba que lo compruebe y al menos una comprobación automática. Mínimo privilegio, secretos fuera de Git y de la imagen, entradas no fiables validadas.

## ¿Qué? ¿Para qué? ¿Impacto?

Se documentan en la teoría y en el código donde aportan: qué hace una pieza, para qué existe y qué pasa si falta o se cambia. Un comentario no repite lo que ya dice la línea de código ni lo que ya explicó otro comentario.

## Estructura de una semana

```
bootcamp/week-NN-nombre_del_tema/
├── README.md               objetivos, prerrequisitos, contenidos, tiempo, entregables
├── rubrica-evaluacion.md   conocimiento 30 %, desempeño 40 %, producto 30 %
├── checks.json             comprobaciones automáticas del proyecto
├── 0-assets/               SVG, solo los que aclaran algo
├── 1-teoria/NN-tema.md
├── 2-practicas/NN-tema.md  o NN-tema/README.md si trae archivos
├── 3-proyecto/README.md    y starter/ con el punto de partida
├── 4-recursos/             ebooks-free, videografia y webgrafia
└── 5-glosario/README.md
```

- La tabla de tiempo del README suma **14 h exactas**. Reparto habitual: teoría 3 h, prácticas 6 h, proyecto 4 h, evaluación y repaso 1 h.
- `checks.json` se escribe antes que el contenido. Falla con el punto de partida y pasa con la solución.

## Diagramas

SVG con fondo `#0f172a`, colores planos y fuente `Arial, Helvetica, sans-serif`. Sin degradados, sombras ni arte ASCII para diagramas. Llevan `viewBox`, `role="img"`, `<title>` y `<desc>`, y están enlazados desde un documento.

| Color | Uso |
|---|---|
| `#1e293b` | Cajas |
| `#38bdf8` | Flujo y elemento principal |
| `#34d399` | Estado correcto |
| `#fbbf24` | Aviso o decisión |
| `#f87171` | Fallo |
| `#e2e8f0` | Texto |

## Navegación

Cada documento termina con una tabla Anterior y Siguiente. **No se escribe a mano:**

```bash
python3 scripts/navegacion.py          # la genera
python3 scripts/navegacion.py --check  # falla si está desactualizada
```

## Cerrar una semana

1. `./scripts/verificar-semana.sh NN` pasa con la solución y falla con el punto de partida.
2. Marcar la semana con ✅ y sus dos enlaces en `bootcamp/README.md`.
3. `python3 scripts/navegacion.py` y `python3 scripts/verificar_contenido.py`.
4. SVG revisados a la vista.
5. Commit y push. Cada sesión de trabajo cubre como máximo 5 semanas.

<!-- uso-ia:inicio -->
## Uso de IA e integridad académica

- Toda semana nueva lleva el aviso de uso de IA en el proyecto y en la rúbrica, antes del primer `##`.
  Copia el bloque `uso-ia` de una semana existente y ajusta los enlaces.
- La norma está en `docs/uso-de-ia.md`. No la contradigas en enunciados ni rúbricas.
<!-- uso-ia:fin -->
