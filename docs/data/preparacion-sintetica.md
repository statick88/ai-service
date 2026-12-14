# Preparación reproducible de muestras sintéticas

Responde a [#3](https://github.com/statick88/ai-service/issues/3). La muestra y la política
autorizadas son **fixtures sintéticos; rechazar el lote inválido**, informar errores,
no generar resultados parciales y conservar la entrada. No se usan registros reales.

## Ejecutar con Docker

Desde la raíz del repositorio, sin Python en el host:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-prepare -f compose.yaml build ai-check
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-prepare -f compose.yaml run --rm -T --no-deps ai-check python -m app.prepare_data --help
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-prepare -f compose.yaml run --rm -T --no-deps ai-check python -m app.prepare_data < tests/fixtures/prepare-valid.json
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-prepare -f compose.yaml run --rm -T --no-deps ai-check python -m app.prepare_data < tests/fixtures/prepare-invalid.json
```

La última ejecución debe terminar con exit 1; no es un ejemplo exitoso.
Las imágenes copian código/fixtures: reconstruir tras cambios. No hay volúmenes ni
escrituras a base de datos. Docker puede escribir sus diagnósticos en stderr; las
garantías siguientes describen los streams del comando Python, no del build.

## Interfaz y resultado

El comando público `python -m app.prepare_data` lee JSON por stdin.
El sobre técnico exige exactamente los arrays `products`, `orders` y
`distributions`; cada fila contiene solo los campos de su tabla.
Es un snapshot sintético autocontenido: las FK deben resolverse dentro del lote.
**No es el contrato de entrada/salida del recomendador ni una nueva API HTTP.**

| Caso | Exit | stdout | stderr | Efectos |
|---|---|---|---|---|
| Válido | 0 | JSON determinista con `prepared`, `transformations:[]`, `excluded:[]` y salto final | Vacío | Valores y orden de filas conservados; ninguna transformación ni exclusión |
| Inválido | 1 | Vacío | JSON `{"errors":[...]}` con rutas de los errores y salto final | Lote completo rechazado, incluso sus filas válidas; sin salida preparada parcial ni modificación de entrada |

No hay archivos de salida administrados por el comando, timestamps, azar ni estado
persistido. La serialización ordena claves JSON, no filas ni recomendaciones.
No se recortan textos ni se imputan valores. Los registros repetidos con distinta PK
se conservan: no se aplica deduplicación de negocio ni se excluye nada silenciosamente.

## Restricciones y justificación

Fuente estructural: [DDL backend b56996d](https://github.com/statick88/backend/blob/b56996d14f2ce97b21503650fd64ce0b762fd99d/src/database/database.service.ts#L160-L181),
[inventario integrado](inventario-datos.md) y [matriz #21](matriz-aptitud-datos.md).

- UUID válidos y PK únicas por tabla; comparar UUID equivalentes no altera su representación de salida.
- `products.name/category`: texto de hasta 160/80 caracteres, no vacío tras retirar
  espacios ASCII para comprobar el CHECK; se conserva el texto original.
- `orders.quantity`: entero entre 1 y 2147483647, sin coerción desde bool, texto o decimal.
- FK `orders.product_id → products.id` y `distributions.order_id → orders.id`.
- `distributions.status`: `pending`, `in_transit` o `delivered`; no se evalúan transiciones.

Se rechaza el lote ante cualquier infracción, en vez de eliminar o corregir filas.
Los fixtures contienen solo identificadores/textos artificiales; el válido conserva dos
productos con igual nombre/categoría y distinta PK. El inválido cambia nombre a blanco
y cantidad a cero; se informan ambos errores, sin entregar el resto como preparado.
Las pruebas públicas verifican bytes de entrada intactos, streams, exit y ausencia de
archivos adicionales, además de límites, FK y PK.

La autorización sintética **no** acredita calidad/cobertura/frescura/permiso de datos
reales, semántica de demanda, duplicados de negocio, reglas, modelo ni contrato de #30.
D-02/D-03/D-05 siguen pendientes; no se añaden stock, fechas ni señales inventadas.
