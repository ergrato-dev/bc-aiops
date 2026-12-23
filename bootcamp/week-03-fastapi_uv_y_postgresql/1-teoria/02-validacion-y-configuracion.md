# Validación y configuración

Un servicio recibe datos de dos sitios: de quien llama y del entorno donde se ejecuta. En los dos casos se comprueban **antes** de usarlos.

## Todo lo que entra es sospechoso

La **frontera de confianza** es la línea entre lo que controlas y lo que no. La petición HTTP viene de fuera. Aunque tu página web valide un formulario, cualquiera puede enviar otra cosa con `curl`.

**¿Para qué validar en la entrada?** Para que el resto del código trabaje con datos que ya cumplen las reglas.
**¿Impacto?** Sin validación, el dato malo llega a la base de datos o produce un `500` lejos de su origen.

## Modelos de Pydantic

**Pydantic** comprueba datos a partir de una clase:

```python
class LoanIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    book_id: int = Field(ge=1, le=MAX_ID)
    member_code: str = Field(pattern=r"^[A-Z]{2}-[0-9]{4}$")
    days: int = Field(default=14, ge=1, le=30)
```

| Elemento | Qué exige |
|---|---|
| `int`, `str` | El tipo |
| `ge`, `le` | Mínimo y máximo, ambos incluidos |
| `pattern` | Una forma exacta, escrita como expresión regular |
| `default` | El valor si no se envía |
| `extra="forbid"` | Rechazar los campos desconocidos |

El patrón se lee así: `^` inicio, `[A-Z]{2}` dos mayúsculas, un guion, `[0-9]{4}` cuatro cifras y `$` final.

Se escribe **lo que se permite**, no lo que se prohíbe. Una lista de caracteres peligrosos siempre se queda corta; una forma exacta, no.

`MAX_ID` es 2 147 483 647, el mayor número que cabe en una columna `integer` de PostgreSQL. Sin ese límite, un número enorme pasa la validación, falla en la base de datos y produce un `500`.

## Un modelo para entrar y otro para salir

`LoanOut` describe la respuesta. FastAPI envía **solo** los campos que aparecen en él. Si mañana la tabla gana una columna interna, no se publica por accidente.

## Guardar menos datos personales

El préstamo guarda `member_code`, no el nombre ni el documento del socio. Lo que no guardas no se filtra. Además, estos datos acabarán en logs, métricas y, más adelante, en un modelo de lenguaje.

## Configuración fuera del código

La misma imagen se ejecuta en tu equipo, en pruebas y en producción. Lo que cambia entre ellos es la **configuración**: servidor, usuario, tamaño del grupo de conexiones.

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(secrets_dir="/run/secrets")

    db_host: str = "postgres"
    db_user: str = "service_app"
    db_password: SecretStr
    db_pool_size: int = Field(default=5, ge=1, le=20)
```

Pydantic busca cada campo en las variables de entorno (`DB_HOST`) y después en un archivo con su nombre dentro de `/run/secrets`. Si falta `db_password`, el programa no arranca.

**¿Impacto?** Fallar al arrancar es mejor que fallar en la primera petición: el error aparece cuando estás mirando.

## Secretos en archivos, no en variables

En la semana 02 la contraseña viajaba en una variable de entorno. Funciona, pero se ve en más sitios de los necesarios:

| | Variable de entorno | Archivo en `/run/secrets` |
|---|:--:|:--:|
| Aparece en `docker inspect` | Sí | No |
| La heredan los procesos hijos | Sí | No |
| Sale en un volcado del entorno al fallar | Sí | No |
| La lee quien ejecute código en el contenedor | Sí | Sí |

La última fila importa: un archivo reduce la exposición, no la elimina. Por eso además se limita lo que esa contraseña permite hacer, que es el tema del [cuarto documento](04-minimo-privilegio-y-migraciones.md).

`SecretStr` evita otro descuido: al imprimirlo muestra `**********`. Para obtener el valor hay que pedirlo con `get_secret_value()`, y eso se ve en una revisión de código.
## Comprueba que lo entendiste

1. La página web ya valida el formulario. ¿Por qué validar otra vez en la API?
2. ¿Qué consigue `extra="forbid"` si alguien envía `"role": "admin"`?
3. ¿Un secreto en un archivo está a salvo de quien ejecute código dentro del contenedor?

<details>
<summary>Respuestas</summary>

1. Porque la petición puede no venir de la página. La validación del navegador es comodidad; la del servidor es seguridad.
2. La petición se rechaza con `422`. Así se nota el intento, o el error de escritura, en lugar de ignorarlo.
3. No. Puede leerlo igual que el programa. Por eso el usuario de la base de datos debe tener los permisos mínimos.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← HTTP y API](01-http-y-api.md) | [SQL y transacciones →](03-sql-y-transacciones.md) |
