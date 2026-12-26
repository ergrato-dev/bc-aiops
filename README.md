<p align="center">
  <img src="assets/bootcamp-header.svg" alt="Bootcamp AIOps de cero a avanzado: 43 semanas, 602 horas" width="900">
</p>

# Bootcamp AIOps — de cero a avanzado

Aprende a operar sistemas con ayuda de datos, modelos y agentes, y a operar esos modelos con el mismo rigor que cualquier otro servicio.

| Dato | Valor |
|---|---|
| Duración | 43 semanas, 14 h por semana, 602 horas |
| Modalidad | Autoestudio, 100 % práctico |
| Entrada | Python básico (variables, funciones, listas, diccionarios) y abrir una terminal |
| Salida | Diseñas, operas y defiendes una plataforma AIOps con autonomía controlada |
| Equipo | 16 GB de RAM y 60 GB libres. No necesitas GPU |
| Coste | Cero: todo laboratorio se completa con software abierto en tu equipo |

## Qué vas a construir

Trabajas con dos piezas que crecen juntas:

- **Tu servicio**, una API con base de datos del dominio que te asigna el instructor. Es el sistema que operas y rompes a propósito.
- **`centinela`**, tu plataforma AIOps. Empieza agrupando alertas en la semana 01 y termina investigando incidentes y proponiendo correcciones que tú apruebas.

Los detalles están en el [proyecto hilo conductor](docs/proyecto-hilo-conductor.md).

<!-- uso-ia:inicio -->
## 🤖 Uso de IA e integridad académica

> [!IMPORTANT]
> **Puedes usar IA, pero es obligatorio declararla y citarla.** Toda entrega incluye un archivo
> `USO-IA.md`, también si no usaste IA. Sin esa declaración, la entrega no se evalúa. Ocultar el uso de
> IA se trata como plagio.

- 📜 [Política de uso de IA](docs/uso-de-ia.md): qué se declara, cómo se cita y cómo afecta la evaluación.
- 📝 [Plantilla `USO-IA.md`](docs/plantillas/USO-IA.md): cópiala en cada entrega.

Este material se elaboró con asistencia de IA generativa. El historial de commits registra la participación de Claude (Anthropic). El autor del bootcamp responde por su contenido.
<!-- uso-ia:fin -->

## Las ocho fases

| Fase | Semanas | Al terminar, eres capaz de |
|---|:--:|---|
| 1. Base operable | 01-04 | Levantar, explicar y diagnosticar un servicio real |
| 2. Telemetría y datos | 05-10 | Convertir métricas, logs y trazas en datos etiquetados |
| 3. Detección y predicción | 11-19 | Detectar y predecir con modelos medidos |
| 4. De la señal al incidente | 20-24 | Pasar de cientos de alertas a una causa probable |
| 5. LLM y agentes | 25-30 | Construir un agente que investiga con evidencia |
| 6. Remediación autónoma | 31-34 | Corregir fallos de forma reversible y auditada |
| 7. Operar la IA | 35-38 | Mantener modelos y LLM en producción |
| 8. Plataforma y maestría | 39-43 | Diseñar, gobernar y defender la plataforma completa |

El [índice de semanas](bootcamp/README.md) muestra qué está publicado. El [temario](docs/temario.md) detalla cada una.

## Empieza aquí

1. Sigue [Preparar el entorno](docs/setup-entorno.md): instala cada herramienta y comprueba que funciona.
2. Abre la [semana 01](bootcamp/week-01-que_es_aiops/README.md) y avanza con la tabla que hay al pie de cada página.

## Principios

- **Primero lo simple.** Cada modelo compite contra una línea base sencilla. Si no la supera, no se usa.
- **Evidencia antes que opinión.** Un detector, una causa raíz o un agente se aceptan con números.
- **La automatización se gana.** Primero observa, después recomienda y solo al final actúa, con límites y vuelta atrás.
- **Tus datos no salen de tu equipo.** El LLM corre en local. Usar una API externa es opcional.

## Licencia

[CC BY-NC-SA 4.0](LICENSE). Encontraste un error: abre un issue siguiendo [CONTRIBUTING](CONTRIBUTING.md).
