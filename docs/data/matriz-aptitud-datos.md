# Matriz de aptitud de datos

Esta matriz responde a [ai-service#21](https://github.com/statick88/ai-service/issues/21): documenta únicamente lo observable en el esquema declarado y el inventario revisado para los nueve campos. No evalúa calidad de datos desplegados ni autoriza su uso.

## Alcance y fuentes

- Inventario documental inmutable: [inventario de datos, `d9dfcd26`](https://github.com/statick88/ai-service/blob/d9dfcd26eab0b65cb17ca22566b75ed7924418b9/docs/data/inventario-datos.md). Es evidencia documental en un PR abierto, no un dataset ni una aprobación de negocio.
- DDL inmutable: [`database.service.ts`, líneas 160–181, `6e4e7c01`](https://github.com/statick88/backend/blob/6e4e7c01060505a3d393434cc95fd79351350fe2/src/database/database.service.ts#L160-L181). Las restricciones descritas son declaradas; estas fuentes no prueban que se hayan instalado o ejecutado en una base desplegada.

**Convención.** `NO OBSERVADO` significa que no se revisó una muestra autorizada. No permite inferir que no existan registros desplegados. En cada fila, permiso de uso y cobertura son **no documentados en las fuentes revisadas**.

## Matriz por campo

| Campo | Faltantes y blancos: restricción declarada | Duplicados: restricción declarada | Resultado en datos reales | Limitación y evidencia necesaria |
|---|---|---|---|---|
| `products.id` | PK: rechaza `NULL`. | PK: rechaza IDs duplicados; no prueba cero duplicados en registros no vistos. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada para contar nulos y duplicados. |
| `products.name` | `NOT NULL`; `btrim` entre 1 y 160 rechaza vacío o solo espacios. | Sin `UNIQUE`; nombres repetidos permitidos. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |
| `products.category` | `NOT NULL`; `btrim` entre 1 y 80 rechaza vacío o solo espacios. | Sin `UNIQUE`; categorías repetidas permitidas y no son automáticamente duplicados de negocio. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |
| `orders.id` | PK: rechaza `NULL`. | PK: rechaza IDs duplicados; no prueba cero duplicados en registros no vistos. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada para contar nulos y duplicados. |
| `orders.product_id` | `NOT NULL`; FK declarada a `products.id`. | Valores repetidos permitidos; una FK repetida no es automáticamente un duplicado de negocio. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |
| `orders.quantity` | `NOT NULL`; `CHECK (quantity > 0)`. | Valores repetidos permitidos; cantidades repetidas no son automáticamente duplicados de negocio. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |
| `distributions.id` | PK: rechaza `NULL`. | PK: rechaza IDs duplicados; no prueba cero duplicados en registros no vistos. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada para contar nulos y duplicados. |
| `distributions.order_id` | `NOT NULL`; FK declarada a `orders.id`. | Valores repetidos permitidos; una FK repetida no es automáticamente un duplicado de negocio. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |
| `distributions.status` | `NOT NULL`; `CHECK` limitado a `pending`, `in_transit` o `delivered`. | Valores repetidos permitidos; estados repetidos no son automáticamente duplicados de negocio. | **NO OBSERVADO** | Permiso y cobertura: no documentados en las fuentes revisadas. Muestra autorizada y criterio de duplicado de negocio aprobado. |

## Limitaciones pendientes

El DDL revisado no declara stock, movimientos, ubicación, marcas de tiempo ni lead time. Su ausencia en estas fuentes deja esas dimensiones pendientes; no permite inventar columnas ni concluir que no existan datos en producción. Tampoco hay evidencia de frescura, calidad de toda la población, certificación o regla de duplicado de negocio.

No se aprueba con esta matriz ninguna métrica, autorización, modelo ni contrato, y no resuelve decisiones de negocio `D-02` o `D-03`.

## Mapeo de aceptación y evidencia siguiente

- **S2–S3:** la matriz identifica restricciones observables de faltantes, blancos, duplicados y limitaciones para los nueve campos inventariados.
- **S4:** cada resultado real, permiso y cobertura se declara como no observado o no documentado, sin atribuir calidad no comprobada.
- Para evaluar datos reales se requiere una muestra autorizada, su cobertura documentada y un criterio de duplicado de negocio aprobado.
