# Diseño académico sintético: selección por conteo

**Aprobado solo como diseño académico, sin validez operativa.** Responde a
[#4](https://github.com/statick88/ai-service/issues/4) dentro de la
[aclaración humana de alcance](https://github.com/statick88/ai-service/issues/4#issuecomment-7709624831).
No implementa motor, modelo, endpoint ni contrato backend. El
[contrato operativo](../contract/recommendation.md) sigue pendiente.

## Decisión y fuentes

La decisión humana eligió «Demostración académica exclusivamente sintética» y aprobó
conjuntamente el paquete completo: conteo, UUID canónico, campos de salida/reasons,
abstención, baseline y los cinco casos siguientes (trazabilidad central Engram #2322/#2326,
propuesta #2323). Esa aprobación es específica de este diseño, no heredada de #3.
No aprueba recomendaciones reales ni las reglas de #30.

Fuentes versionadas:
- [Preparación sintética #3, commit af06b8c](https://github.com/statick88/ai-service/blob/af06b8c3a4a30b44f4f241d9d64c6f5177aa3cba/docs/data/preparacion-sintetica.md).
- [Fixture válido](https://github.com/statick88/ai-service/blob/5f86c3246ebab43a795d4be97d9df598d80d175a/tests/fixtures/prepare-valid.json)
  y [fixture inválido](https://github.com/statick88/ai-service/blob/5f86c3246ebab43a795d4be97d9df598d80d175a/tests/fixtures/prepare-invalid.json).
- [DDL backend b56996d](https://github.com/statick88/backend/blob/b56996d14f2ce97b21503650fd64ce0b762fd99d/src/database/database.service.ts#L160-L181),
  [inventario](../data/inventario-datos.md) y [matriz #21](../data/matriz-aptitud-datos.md).
  El DDL sustenta tipos/restricciones, **no** la regla académica de conteo.

## C1: objetivo, entradas, salida y supuestos

Objetivo artificial: seleccionar una ficha de producto por el número de registros
sintéticos que la referencian, para demostrar selección determinista y explicable.
No significa necesidad de reposición, demanda, venta ni prioridad comercial.

Se recibe conceptualmente el snapshot completo de nueve campos ya válido según #3.
No se añade ninguna columna ni se transforma la entrada.

| Campo | Semántica artificial aprobada |
|---|---|
| `products.id` | Identidad de una ficha candidata |
| `orders.id` | Identidad de un registro individual para este ejercicio |
| `orders.product_id` | Vínculo del registro con una ficha |
| `name/category/quantity` y campos de `distributions` | Se validan y conservan según #3, pero no influyen en selección |

Cada registro con PK distinta cuenta una vez, incluso si repite producto/cantidad.
No hay deduplicación de negocio. `quantity` **no** se interpreta como demanda.
Las FK están contenidas en el snapshot sintético, sin consultas ni datos externos.

### Pseudológica descriptiva, no implementación

1. Someter todo el lote a la validación estructural atómica de #3.
   Si es inválido, conservar entrada e informar sus errores, sin ejecutar selección.
2. Si `orders` está vacío, ambos métodos se abstienen.
3. Prototipo: contar registros por `product_id` y elegir la ficha con mayor conteo.
   Incluir todas las fichas de `products`, con conteo cero cuando no tengan registros.
   Resolver empates comparando UUID en su representación canónica ascendente.
4. Baseline: elegir la ficha de menor UUID canónico, ignorando los conteos.
5. Ambos informan el conteo de la ficha efectivamente elegida, incluso cero en la baseline.
   Son UUID de entrada; la forma canónica se usa para comparar, no como señal de negocio.

La FK implica al menos una ficha si existen registros válidos. Sin registros no se
inventa un candidato. No se evalúan transiciones logísticas ni horizontes temporales.

### Resultado conceptual y explicación

No es una API publicada ni la salida de la CLI de preparación. Los cuatro campos
propuestos son exclusivos del diseño académico aprobado.

| Campo | Candidato | Abstención |
|---|---|---|
| `status` | `candidate` | `abstain` |
| `product_id` | UUID de la ficha seleccionada | `null` |
| `order_record_count` | Entero, número de registros vinculados | `null` |
| `reason` | Prototipo: `highest_synthetic_order_record_count`; baseline: `smallest_synthetic_product_uuid` | `no_order_records` |

La explicación se reconstruye con ficha, contador, método y regla de desempate:
«ficha elegida por mayor conteo, empate por UUID» o «menor UUID, ignorando conteos».
No se añade un score, probabilidad aprendida ni justificación comercial.

## C2: baseline, oráculos completos y revisión de evaluabilidad

Baseline definida: menor UUID, misma entrada y mismo universo de fichas que el prototipo.
La comparación es contra salidas manuales acordadas, no contra ventas o demanda reales.
P1 = `00000000-0000-4000-8000-000000000001`;
P2 = `00000000-0000-4000-8000-000000000002`.
O1 = `00000000-0000-4000-8000-000000000003`.
Los alias P1/P2 del texto corresponden a esos UUID; los oráculos usan sus valores completos.

### Caso 1: fixture válido original

Dos fichas y un registro O1 vinculado a P1. Conteos P1=1, P2=0.

```json
{"case":1,"prototype":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000001","order_record_count":1,"reason":"highest_synthetic_order_record_count"},"baseline":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000001","order_record_count":1,"reason":"smallest_synthetic_product_uuid"}}
```

### Caso 2: mismo registro vinculado a P2

Cambiar solo `orders[0].product_id` a P2 en el fixture válido.
La distribución sigue referenciando O1. Conteos P1=0, P2=1.

```json
{"case":2,"prototype":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000002","order_record_count":1,"reason":"highest_synthetic_order_record_count"},"baseline":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000001","order_record_count":0,"reason":"smallest_synthetic_product_uuid"}}
```

La baseline con count=0 es deliberada: no copia el conteo del ganador del prototipo.

### Caso 3: empate

Sobre el original agregar un registro con id `00000000-0000-4000-8000-000000000005`,
`product_id=P2`, `quantity=1`. Mantener el resto.
Conteos P1=1, P2=1. Ambos eligen P1 por UUID canónico.

```json
{"case":3,"prototype":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000001","order_record_count":1,"reason":"highest_synthetic_order_record_count"},"baseline":{"status":"candidate","product_id":"00000000-0000-4000-8000-000000000001","order_record_count":1,"reason":"smallest_synthetic_product_uuid"}}
```

### Caso 4: sin registros

Conservar las fichas del original; usar `orders=[]` y `distributions=[]` para mantener FK válidas.
Ambos se abstienen; no se elige P1 solo porque existe.

```json
{"case":4,"prototype":{"status":"abstain","product_id":null,"order_record_count":null,"reason":"no_order_records"},"baseline":{"status":"abstain","product_id":null,"order_record_count":null,"reason":"no_order_records"}}
```

### Caso 5: fixture inválido de #3

Nombre de P1 en blanco y quantity de O1 igual a cero. La preparación ya existente
rechaza el lote antes de ambos métodos. No hay candidato, abstención exitosa ni
resultado parcial que comparar. Entrada intacta, exit 1, stdout vacío y stderr:

```json
{"errors":["products[0].name: expected nonblank text of at most 160 characters","orders[0].quantity: expected integer between 1 and 2147483647"]}
```

## Repetibilidad y veredicto documental

Para una evaluación posterior registrar: versión del fixture original y sus cambios
del caso, identificador del caso, versión de esta regla/baseline, restricciones de #3,
resultado completo de cada método, errores y coincidencia con su oráculo.
Repetir la misma entrada/configuración debe producir el mismo resultado completo.
La comparación de salida incluye los cuatro campos y las reglas de explicación,
desempate, count=0, abstención y rechazo; no solo el producto elegido.

La revisión manual confirma C2 en alcance de **diseño evaluable**: cada entrada tiene
un resultado definido y la aritmética 1/0, 0/1, 1/1 puede contrastarse contra la baseline.
El caso 2 los distingue; los casos 4/5 impiden presentar ausencia o error como candidato.
Esto no declara una evaluación ejecutada de un motor inexistente ni superioridad del
modelo. No se fijan métricas comerciales, umbrales aprendidos ni partición de datos reales.

C1 queda documentado en las secciones objetivo/entradas/resultado/supuestos; C2 en
baseline/oráculos/repetibilidad. El cumplimiento se limita al alcance humano académico
visible de #4. Este documento no completa el diseño operativo de abastecimiento,
contrato backend, modelo inicial ni sistema experto #30.
