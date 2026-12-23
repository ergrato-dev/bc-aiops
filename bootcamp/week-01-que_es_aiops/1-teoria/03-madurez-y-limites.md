# Madurez y límites

La autonomía no se enciende de golpe. Se gana nivel a nivel, con pruebas de que el nivel anterior funciona.

![Escalera de cinco niveles, de reactivo a autónomo dentro de límites](../0-assets/02-niveles-de-madurez.svg)

| Nivel | Qué hace la máquina | Qué hace la persona | Qué necesitas para subir |
|---|---|---|---|
| **0 Reactivo** | Nada | Se entera por las quejas | Medir el servicio |
| **1 Observable** | Muestra señales y avisa | Interpreta todo | Datos fiables y pocas alertas |
| **2 Asistido** | Agrupa, resume y sugiere | Investiga y corrige | Sugerencias medidas y acertadas |
| **3 Supervisado** | Prepara la corrección | Aprueba o rechaza | Correcciones probadas y reversibles |
| **4 Autónomo acotado** | Corrige casos conocidos | Define límites y audita | Límites, vuelta atrás y botón de parada |

El nivel se asigna **por tarea**, no por empresa. Es razonable reiniciar un proceso colgado en el nivel 4 y, a la vez, no permitir jamás que una máquina borre datos sin aprobación.

## Tres preguntas antes de automatizar

1. **¿Qué pasa si se equivoca?** Reiniciar un servicio de más cuesta segundos. Borrar la base de datos equivocada cuesta la empresa.
2. **¿Se puede deshacer?** Si no, exige que una persona apruebe.
3. **¿Cómo sabré que se equivocó?** Si no puedes comprobar el resultado, no automatices la acción.

## Cuándo no usar IA

- **No hay datos fiables.** Un modelo entrenado con relojes desajustados y huecos aprende los errores.
- **Una regla lo resuelve.** «El certificado vence en 10 días» es una resta, no un problema de aprendizaje.
- **El problema es de proceso.** Si nadie atiende las alertas, detectarlas mejor no cambia nada.
- **Nadie puede explicar la decisión** y alguien tendrá que responder por ella.

## Riesgos propios de AIOps

| Riesgo | Cómo se ve | Cuándo lo tratas |
|---|---|---|
| Silenciar lo importante | El incidente real se clasificó como ruido | Desde hoy, midiendo |
| Confundir coincidencia con causa | Se culpa a lo primero que falló | Semanas 22 y 23 |
| Cambio del entorno | El modelo aprendió un sistema que ya no existe | Semana 36 |
| Instrucciones ocultas en los datos | Un log le dice al agente qué hacer | Semana 30 |
| Exceso de confianza | Nadie revisa porque «lo dice la IA» | Semanas 34 y 41 |

## Comprueba que lo entendiste

1. ¿En qué nivel está un sistema que agrupa alertas y propone la causa, pero no toca nada?
2. ¿Pondrías en el nivel 4 una acción que borra archivos antiguos? ¿Bajo qué condiciones?

<details>
<summary>Ver respuestas</summary>

1. En el nivel 2, asistido.
2. Solo si los límites son claros (qué carpeta, qué antigüedad), existe copia de seguridad para deshacerlo y se comprueba el resultado. Sin copia, nivel 3 como máximo.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Qué es AIOps](02-que-es-aiops.md) | [Medir el valor →](04-medir-el-valor.md) |
