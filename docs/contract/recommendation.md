# Contrato documental del recomendador de abastecimiento

Este documento responde a [ai-service#11](https://github.com/statick88/ai-service/issues/11). Delimita únicamente lo que las fuentes revisadas permiten afirmar; no define una API de recomendación operativa ni autoriza un modelo, datos o decisiones de abastecimiento.

## Estado actual verificable

El servicio conserva `GET /health`, que responde `200` con `{"status":"ok"}`, y expone el [contrato HTTP académico local](academic-api.md) `POST /academic/prototype`. Esta demostración sintética no entrenada no define el contrato operativo de recomendaciones ni un consumidor backend operativo acordado; este documento mantiene pendientes esas decisiones. El [acuerdo académico local #8](academic-consumer.md) no resuelve el contrato operativo.

Por tanto, **no existe todavía un contrato operativo de entrada, salida o explicación para recomendaciones de abastecimiento**. Ningún consumidor debe inferir un endpoint, una forma JSON, una métrica, un ranking o una explicación disponibles a partir de este documento.

## Hechos documentados que podrían requerir decisión posterior

La [matriz de aptitud de datos](../data/matriz-aptitud-datos.md) enlaza evidencia documental inmutable del inventario y del DDL revisado. Describe, sin aprobar su uso, estos campos observables:

| Entidad | Campos documentados | Estado para un contrato de recomendación |
| --- | --- | --- |
| `products` | `id`, `name`, `category` | Candidatos documentales; no aprobados como entrada ni salida. |
| `orders` | `id`, `product_id`, `quantity` | Candidatos documentales; no aprobados como entrada ni salida. |
| `distributions` | `id`, `order_id`, `status` | Candidatos documentales; no aprobados como entrada ni salida. |

La matriz documenta que permiso de uso, cobertura, calidad y frescura no están documentados en las fuentes revisadas. También indica que stock, movimientos, ubicación, marcas de tiempo y *lead time* no están declarados por el DDL revisado. Estos límites impiden presentar cualquiera de los campos como señal suficiente para una recomendación.

## Contrato pendiente de aprobación

| Parte del contrato | Estado actual | Evidencia necesaria antes de fijarla |
| --- | --- | --- |
| Entradas | **Pendiente / no aprobada.** No se define identidad, catálogo, historial, contexto, filtros ni reglas de validación. | Fuente autorizada, cobertura y propósito de cada campo; decisión de negocio sobre los datos admisibles. |
| Salidas | **Pendiente / no aprobada.** No se define ítem recomendado, identificador, orden, puntaje, límite ni caso sin resultados. | Decisión de negocio y criterios verificables que asocien cada campo de salida con información aprobada. |
| Explicación | **Pendiente / no aprobada.** No se define razón legible, señal técnica, trazabilidad ni política de ausencia. | Requisito de explicabilidad, semántica acordada y fuente verificable de cada razón. |
| Errores y compatibilidad | **Pendiente / no aprobada.** No se define versión, códigos de error ni garantías de determinismo. | Contrato de API aprobado y pruebas públicas correspondientes. |

## Límites explícitos

- Este documento no convierte los nueve campos documentados en un dataset autorizado ni confirma registros desplegados.
- No declara métricas, calidad de datos, reglas de negocio, permisos, cobertura, modelo, ranking ni integración.
- No añade ni modifica endpoints, schemas Python, fixtures, dependencias o lógica del servicio.
- Cualquier contrato ejecutable posterior debe partir de evidencia autorizada y pruebas que cubran sus campos, errores y explicaciones acordadas.
