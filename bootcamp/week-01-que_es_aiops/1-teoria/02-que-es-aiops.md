# Qué es AIOps

**AIOps** (*Artificial Intelligence for IT Operations*) es aplicar análisis de datos, aprendizaje automático y modelos de lenguaje a la operación de sistemas.

**¿Para qué?** Para que una persona dedique su tiempo a decidir, y no a leer cientos de avisos y buscar en decenas de pantallas.

**¿Impacto?** Bien hecha, acorta el tiempo entre que algo falla y se arregla. Mal hecha, añade otra fuente de avisos en la que nadie confía.

## El ciclo

![Observar, detectar, decidir y actuar; el resultado de actuar vuelve a observarse](../0-assets/01-ciclo-aiops.svg)

| Etapa | Pregunta que responde | Ejemplo en la biblioteca |
|---|---|---|
| **Observar** | ¿Qué está pasando? | Cada petición tarda 80 ms y falla 1 de cada 500 |
| **Detectar** | ¿Esto es normal? | Son las 02:43 y fallan 1 de cada 3 |
| **Decidir** | ¿Qué es, cuánto importa y qué lo causa? | Todo empezó en `database` |
| **Actuar** | ¿Qué hago? | Cerrar conexiones colgadas y avisar |

La flecha de vuelta es la más olvidada. Si actúas y no compruebas el efecto, no sabes si arreglaste algo.

## No todo es IA

Cada etapa se puede resolver de tres maneras:

| Manera | Ejemplo | Ventaja | Desventaja |
|---|---|---|---|
| **Regla** | «Avisa si el disco pasa del 90 %» | Se entiende y se prueba | Hay que escribir cada caso |
| **Estadística o ML** | «Avisa si se sale de lo habitual un lunes a esta hora» | Se adapta a los datos | Necesita historia y falla de formas menos obvias |
| **Modelo de lenguaje** | «Resume estos logs y propón una hipótesis» | Trabaja con texto libre | Puede afirmar cosas falsas con seguridad |

La opción correcta es la más simple que resuelve el problema. En este bootcamp cada modelo se compara con una regla sencilla. Si no la supera, se queda la regla.

Por eso esta semana no usas IA: construyes la referencia que los modelos tendrán que superar.

## Dos sentidos que conviene separar

- **IA para operar:** la IA ayuda a mantener cualquier sistema. Es el núcleo de AIOps y ocupa las semanas 11 a 34.
- **Operar la IA:** los modelos también son software que falla, envejece y cuesta dinero. Sus nombres son **MLOps** y **LLMOps**, y ocupan las semanas 35 a 38.

Necesitas las dos: un detector de anomalías que nadie vigila es un punto ciego nuevo.

## Comprueba que lo entendiste

1. Un programa reinicia un servicio y termina. ¿Qué etapa del ciclo falta?
2. Tienes tres servidores y el disco se llena una vez al año. ¿Regla o modelo?

<details>
<summary>Ver respuestas</summary>

1. Volver a observar: comprobar que el servicio se recuperó.
2. Regla. Con un caso al año no hay datos para entrenar, y el límite es fácil de escribir.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← El problema de operar](01-el-problema-de-operar.md) | [Madurez y límites →](03-madurez-y-limites.md) |
