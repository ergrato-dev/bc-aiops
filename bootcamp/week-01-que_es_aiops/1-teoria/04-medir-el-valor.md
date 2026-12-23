# Medir el valor

«Ahora llegan menos alertas» no demuestra nada: si las borras todas, llegan cero. Para saber si un sistema es bueno necesitas comparar lo que dijo con lo que pasó.

## La verdad de referencia

Es la lista de incidentes que ocurrieron de verdad, elaborada sin mirar el resultado de tu programa. En una empresa sale de los informes de incidentes. Esta semana la genera un programa y la guarda en `data/truth.csv`.

> [!IMPORTANT]
> La verdad sirve para **evaluar**, nunca para decidir. Un programa que la lee durante su trabajo obtiene notas perfectas y no sirve para nada en producción. Se llama **fuga de datos**.

## Aciertos y errores

| | Hubo incidente | No hubo incidente |
|---|---|---|
| **El programa avisó** | Acierto | Falso positivo: molesta |
| **El programa calló** | Falso negativo: peligroso | Silencio correcto |

De ahí salen dos medidas:

- **Precisión:** de lo que avisaste, ¿cuánto era real? `aciertos / avisos`
- **Cobertura** (*recall*): de lo real, ¿cuánto encontraste? `aciertos / incidentes reales`

Ejemplo: hubo 5 incidentes. Tu programa propuso 8 y ahí estaban los 5.

- Precisión: 5 / 8 = 62,5 %. Tres avisos eran falsos.
- Cobertura: 5 / 5 = 100 %. No se escapó ninguno.

Suelen tirar en sentidos opuestos: si avisas ante cualquier cosa, la cobertura sube y la precisión baja. Qué error es peor depende del servicio; en un hospital se acepta más ruido que en una web de recetas.

## Ruido quitado

`1 − (incidentes propuestos / alertas recibidas)`

Con 565 alertas y 5 incidentes: 1 − 5 / 565 = 99,1 %.

Esta cifra **nunca se lee sola**. Un programa que lo junta todo en un único incidente alcanza el 99,8 % y es inútil. Lo comprobarás en la última práctica.

## Medidas de tiempo

| Sigla | Nombre | Qué mide |
|---|---|---|
| **MTTD** | *Mean Time To Detect* | Del inicio del fallo al aviso |
| **MTTA** | *Mean Time To Acknowledge* | Del aviso a que alguien lo atiende |
| **MTTR** | *Mean Time To Restore* | Del inicio del fallo a la recuperación |

![Línea de tiempo de un incidente con los intervalos MTTD, MTTA y MTTR](../0-assets/03-tiempos-de-un-incidente.svg)

Son promedios, y un promedio esconde los casos extremos: nueve incidentes de 5 minutos y uno de 10 horas dan una media de 64 minutos, que no describe a ninguno. Mira siempre también el peor caso.

## Comprueba que lo entendiste

1. Hubo 10 incidentes. Tu programa propuso 6 y todos eran reales. Calcula precisión y cobertura.
2. ¿Por qué `centinela.py` no debe abrir `data/truth.csv`?

<details>
<summary>Ver respuestas</summary>

1. Precisión 6 / 6 = 100 %. Cobertura 6 / 10 = 60 %.
2. Porque en producción esa lista no existe: nadie conoce los incidentes antes de detectarlos.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Madurez y límites](03-madurez-y-limites.md) | [Práctica 1: preparar el proyecto →](../2-practicas/01-preparar-el-proyecto.md) |
