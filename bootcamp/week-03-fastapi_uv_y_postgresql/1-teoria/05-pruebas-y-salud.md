# Pruebas y salud del servicio

Has probado la API a mano con `curl`. Mañana cambiarás una línea y no repetirás las veinte comprobaciones. Una **prueba automática** es un programa que las repite por ti.

## Anatomía de una prueba

**pytest** ejecuta las funciones cuyo nombre empieza por `test_`:

```python
def test_unknown_loan(client):
    assert client.get("/loans/999").status_code == 404
```

- `assert` comprueba una condición. Si es falsa, la prueba falla.
- `client` es una **fixture**: algo que pytest prepara antes de la prueba. Aquí, un cliente de la API con los datos limpios.

## Contra una base de datos de verdad

Se podría sustituir PostgreSQL por un objeto que finge serlo. Sería más rápido, pero no detectaría un error de SQL, un permiso que falta ni una carrera, que es donde están los fallos de este servicio. Por eso las pruebas usan PostgreSQL, en una base de datos aparte: `service_test`.

> [!CAUTION]
> Las pruebas **borran datos** antes de empezar. El código comprueba que el nombre de la base de datos termine en `_test` y se niega a seguir en caso contrario.

## Qué probar

| Tipo | Ejemplo |
|---|---|
| Camino normal | Prestar y consultar |
| Entrada no válida | Un código de socio mal escrito da `422` |
| Límites | Pedir el último ejemplar |
| Concurrencia | Diez peticiones a la vez y un solo ejemplar |
| Seguridad | El usuario del servicio **no puede** borrar |

La última fila prueba que algo **no** ocurre. Son las pruebas que más se olvidan: si alguien amplía un permiso, todo sigue funcionando y nadie lo nota.

Una prueba que nunca has visto fallar no demuestra nada. En la práctica romperás el código a propósito para comprobar que la prueba lo detecta.

## Vivo no es lo mismo que listo

| Ruta | Pregunta | Si falla |
|---|---|---|
| `/health` | ¿El proceso responde? | Hay que reiniciarlo |
| `/ready` | ¿Puede atender ahora? | Hay que dejar de enviarle peticiones |

`/ready` consulta la base de datos y `/health` no.

**¿Impacto?** Si `/health` dependiera de PostgreSQL, al caer la base de datos se reiniciarían todos los servicios a la vez. No arreglaría nada y añadiría un segundo incidente al primero.

Cuando PostgreSQL no está, el servicio responde `503` con la cabecera `Retry-After: 5`, que sugiere cuántos segundos esperar. Al volver la base de datos, se recupera solo, sin reiniciarse.
## Comprueba que lo entendiste

1. ¿Por qué no usar la base de datos del servicio para las pruebas?
2. PostgreSQL está caído. ¿Qué responden `/health` y `/ready`?
3. ¿Para qué una prueba que intenta borrar una tabla con el usuario del servicio?

<details>
<summary>Respuestas</summary>

1. Porque las pruebas borran datos antes de empezar. Un descuido acabaría con los reales.
2. `/health` da `200`, porque el proceso vive. `/ready` da `503`, porque no puede atender.
3. Para enterarte si alguien amplía sus permisos. Sin ella, el cambio no produce ningún error visible.

</details>

<!-- navegacion -->

---

| Anterior | Siguiente |
|:---|---:|
| [← Mínimo privilegio y migraciones](04-minimo-privilegio-y-migraciones.md) | [Práctica 1: tu primera API →](../2-practicas/01-api-minima.md) |
