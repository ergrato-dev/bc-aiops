# Autograding

Cada proyecto semanal trae comprobaciones automáticas. ¿Para qué? Sabes si tu entrega funciona antes de enviarla y, si algo falla, a qué paso volver.

## Comprobar tu proyecto

Desde la carpeta del bootcamp, indica dónde está tu proyecto con `ENTREGA` y qué semana compruebas:

```bash
cd ~/bc-aiops
ENTREGA=~/aiops-gimnasio ./scripts/verificar-semana.sh 01
```

Cambia `gimnasio` por tu slug. Cada línea muestra ✅ o ❌. Debajo de cada ❌ hay una pista con el archivo y el paso que debes repasar. El programa termina con código 0 solo si todo pasa.

## Qué no comprueba

Un programa no sabe si entiendes lo que entregas ni si tu informe razona bien. Eso lo evalúa la rúbrica de cada semana: conocimiento 30 %, desempeño 40 % y producto 30 %.

## Formato de `checks.json`

Solo lo necesitas si quieres saber qué ejecuta cada comprobación.

| Campo | Contenido |
|---|---|
| `id` | Identificador estable |
| `description` | Qué se comprueba. Aparece igual en el proyecto de la semana |
| `command` | Comando de Bash que se ejecuta dentro de tu proyecto |
| `assert` | Condición que debe cumplirse |
| `hint` | Archivo y paso donde se resuelve |

| Condición | Se cumple si |
|---|---|
| `exit0` | El comando termina bien |
| `exit!=0` | El comando falla, porque se espera que falle |
| `stdout~EXPRESIÓN` | La salida coincide con la expresión regular |
| `stdout!~EXPRESIÓN` | La salida no coincide |

Los comandos pueden usar tres variables: `ENTREGA` (tu proyecto), `WEEK` (la carpeta de la semana) y `ROOT` (el bootcamp).

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Perfiles de laboratorio](perfiles-de-laboratorio.md) | [Versiones del stack →](stack-versions.md) |
