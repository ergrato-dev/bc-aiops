# Práctica 1: preparar el proyecto

**Objetivo:** crear un proyecto de Python con uv y generar un día de alertas de la biblioteca.

**Necesitas:** el [entorno preparado](../../../docs/setup-entorno.md). **Tiempo:** 60 min.

## Paso 1. Crear la carpeta

`mkdir` crea una carpeta y `cd` entra en ella. `~` es tu carpeta personal.

```bash
mkdir ~/aiops-biblioteca
cd ~/aiops-biblioteca
pwd
```

`pwd` muestra dónde estás. La salida termina en `/aiops-biblioteca`. Si `mkdir` dice `File exists`, la carpeta ya existe: entra con `cd` y sigue.

## Paso 2. Crear el proyecto de Python

```bash
uv init --bare --python 3.14.10 --name aiops-biblioteca
uv python pin 3.14.10
```

- `uv init` convierte la carpeta en un proyecto. `--bare` evita que añada archivos de ejemplo.
- `uv python pin` anota la versión exacta de Python en `.python-version`. **Impacto:** quien abra tu proyecto usará la misma.

Mira qué se creó. `ls -A` lista los archivos, incluidos los que empiezan por punto, y `cat` muestra el contenido de uno:

```bash
ls -A
cat pyproject.toml
```

`pyproject.toml` es la ficha del proyecto: nombre, versión de Python y librerías. `dependencies` está vacío porque esta semana basta con lo que Python trae de serie.

## Paso 3. Copiar el generador de datos

No tienes una empresa que te preste sus alertas, así que las genera un programa. `cp` copia un archivo; el punto final significa «a la carpeta actual».

```bash
cp ~/bc-aiops/bootcamp/week-01-que_es_aiops/3-proyecto/starter/generate_alerts.py .
```

## Paso 4. Generar el día

```bash
uv run generate_alerts.py biblioteca
```

`uv run` ejecuta el programa con el Python del proyecto. La primera vez descarga Python 3.14.10 y tarda un poco. Después muestra:

```text
565 alertas y 5 incidentes reales en data/
```

`biblioteca` es el **slug**, el nombre corto del dominio. El programa lo usa como semilla del azar: con el mismo slug salen siempre los mismos datos, y con otro slug, un día distinto.

Si obtienes otro número, revisa que escribiste `biblioteca` en minúsculas.

## Paso 5. Guardar el punto de partida

Git guarda fotos de tu proyecto llamadas *commits*, para que puedas volver atrás.

`uv` crea la carpeta `.venv` con el entorno de Python. No se guarda, porque uv la reconstruye cuando haga falta. `.gitignore` es la lista de lo que Git no debe guardar:

```bash
printf '.venv/\n__pycache__/\n' > .gitignore
git init -b main
git add .
git commit -m "chore: start aiops-biblioteca"
```

- `printf ... > .gitignore` escribe dos líneas en el archivo. `__pycache__` guarda copias internas de Python.
- `git init -b main` activa Git en la carpeta con una rama llamada `main`.
- `git add .` elige todos los archivos y `git commit` hace la foto con un mensaje.

Comprueba:

```bash
git status --short
```

Si no muestra nada, todo está guardado.

## Resultado

Tienes un proyecto con Python 3.14.10, dos archivos de datos en `data/` y el primer commit.

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Medir el valor](../1-teoria/04-medir-el-valor.md) | [Práctica 2: leer las alertas →](02-leer-las-alertas.md) |
