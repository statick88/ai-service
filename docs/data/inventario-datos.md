# Inventario verificable de datos del recomendador

**Issue:** [ai-service#9](https://github.com/statick88/ai-service/issues/9) — microtarea de
[#2 Identificación de datos disponibles](https://github.com/statick88/ai-service/issues/2)
(épica [#1](https://github.com/statick88/ai-service/issues/1)).

**Estado:** inventario técnico del estado actual. No es un contrato aprobado ni autoriza
datos, reglas de negocio o métricas.

## Alcance y fuente revisada

- **Fuente única revisada:** repositorio `statick88/backend`, rama `main`, commit
  `b56996d14f2ce97b21503650fd64ce0b762fd99d`.
- **Evidencia primaria:** el DDL que la aplicación ejecuta en tiempo de arranque, en
  `src/database/database.service.ts` (`createSchema()`, `CREATE TABLE IF NOT EXISTS`).
- **Evidencia de apoyo:** los contratos públicos `docs/product-contract.md`,
  `docs/order-contract.md` y `docs/distribution-contract.md`; los controladores
  `src/*/*.controller.ts` (rutas `/api/...`); y `docs/data-model-er.md`,
  `docs/data-integrity-catalog.md`, `docs/requirements-register.md` y
  `docs/ai-service-contract.md`, todos del mismo commit.
- **Objetivo de recomendación considerado:** recomendaciones de abastecimiento/inventario
  (issues [#4](https://github.com/statick88/ai-service/issues/4) y
  [#30](https://github.com/statick88/ai-service/issues/30)).
- **Fuera de alcance:** datos externos al proyecto, sistemas privados de la empresa y
  cualquier dato que no esté respaldado por la evidencia anterior.

En las fuentes del backend revisadas en el commit indicado no se identificaron datos
semilla, fixtures cargados ni exportaciones de registros reales. El inventario describe
**campos declarados en ese snapshot**, no volumen ni contenido de bases desplegadas;
no permite inferir que no existan registros en producción. Las relaciones con el objetivo
son candidatas: `quantity` no constituye demanda de negocio aprobada mientras D-02 siga
pendiente.

## Convenciones de estado

| Estado | Significado |
|---|---|
| **DISPONIBLE (técnico)** | El campo existe en el DDL actual; se expone por la API según el contrato revisado. No implica semántica comercial validada. |
| **PENDIENTE** | El dato sería necesario o útil, pero no hay evidencia suficiente de que exista o de su significado. No debe usarse como disponible. |

## Inventario de campos existentes

**Periodicidad conocida — aplica a cada uno de los nueve campos de la tabla:** ninguna.
Ningún registro tiene marca de tiempo (no existen `created_at`, `updated_at` ni fechas de
pedido o entrega), y los registros solo se crean o actualizan por llamadas a la API, sin
carga programada. Por eso la tabla no repite esta columna.

| Fuente (tabla / API) | Campo | Tipo y restricción en DDL | Restricción de uso | Relación con el objetivo de recomendación | Estado |
|---|---|---|---|---|---|
| `products` / `GET /api/products` | `id` | `UUID`, PK, generado por el servidor | Identificador técnico. | Identifica el producto sobre el que se recomendaría. | DISPONIBLE (técnico) |
| `products` / `GET /api/products` | `name` | `VARCHAR(160)`, `NOT NULL`, longitud recortada 1–160 | Texto libre; sin semántica comercial validada (RF-01). | Solo descriptivo para mostrar la recomendación. | DISPONIBLE (técnico) |
| `products` / `GET /api/products` | `category` | `VARCHAR(80)`, `NOT NULL`, longitud recortada 1–80 | Texto libre; sin catálogo de categorías aprobado. | Posible agrupación; no hay regla aprobada que la use. | DISPONIBLE (técnico) |
| `orders` / `GET /api/orders` | `id` | `UUID`, PK, generado por el servidor | Identificador técnico. | Identifica un pedido. | DISPONIBLE (técnico) |
| `orders` / `GET /api/orders` | `product_id` (`productId` en API) | `UUID`, `NOT NULL`, FK → `products.id` | Semántica comercial del pedido pendiente (D-02). | Relaciona pedidos con productos para contar demanda. | DISPONIBLE (técnico) |
| `orders` / `GET /api/orders` | `quantity` | `INTEGER`, `NOT NULL`, `> 0` (API: ≤ 2 147 483 647) | No se sabe si es venta, compra o reserva (D-02). | Única señal cuantitativa de demanda existente, **sin dimensión temporal**. | DISPONIBLE (técnico) |
| `distributions` / `GET /api/distributions` | `id` | `UUID`, PK, generado por el servidor | Identificador técnico. | Ninguna directa. | DISPONIBLE (técnico) |
| `distributions` / `GET /api/distributions` | `order_id` (`orderId` en API) | `UUID`, `NOT NULL`, FK → `orders.id`; un pedido puede tener 0..n distribuciones | Significado operativo pendiente (D-03). | Indica si un pedido entró en distribución. | DISPONIBLE (técnico) |
| `distributions` / `GET /api/distributions` | `status` | `VARCHAR(20)`, `NOT NULL`, `pending` \| `in_transit` \| `delivered`; solo avanza hacia adelante | Semántica logística de los estados pendiente (D-03). | Podría distinguir demanda entregada de demanda en curso. | DISPONIBLE (técnico) |

## Datos candidatos sin evidencia (PENDIENTES)

Estos datos candidatos no están declarados en el DDL ni documentados en las fuentes
revisadas de ese snapshot. Esto no acredita su inexistencia en otros sistemas o en
producción ni autoriza su uso. Según el registro de requisitos, su disponibilidad y
significado siguen pendientes de decisión; no deben usarse ni simularse como disponibles.

Para estos datos, la **fuente** es "ninguna identificada" y la **periodicidad conocida** es
"desconocida" en las fuentes revisadas. La **restricción de uso** es la misma para todos:
no usarlos ni simularlos hasta que se valide la duda indicada en cada fila.

| Dato candidato | Fuente | Periodicidad conocida | Restricción de uso | Evidencia de ausencia | Duda de validación | Estado |
|---|---|---|---|---|---|---|
| Stock / existencias por producto | Ninguna identificada | Desconocida | No usar hasta validar D-01 | `data-model-er.md`: sin tabla, clave ni regla de inventario | D-01 | PENDIENTE |
| Movimientos de inventario (entradas/salidas) | Ninguna identificada | Desconocida | No usar hasta validar D-01 | Sin tabla; issue `backend#20` en Backlog | D-01 | PENDIENTE |
| Stock mínimo / punto de reorden | Ninguna identificada | Desconocida | No usar hasta validar D-01 y D-05 | Sin campo ni regla aprobada | D-01, D-05 | PENDIENTE |
| Fecha del pedido / series temporales de demanda | Ninguna identificada | Desconocida | No usar hasta validar D-02 | Ninguna tabla tiene marca de tiempo | D-02 | PENDIENTE |
| Fechas de distribución y entrega | Ninguna identificada | Desconocida | No usar hasta validar D-03 | Sin campos de fecha en `distributions`; `distribution-contract.md` excluye fechas | D-03 | PENDIENTE |
| Proveedor y tiempo de reposición | Ninguna identificada | Desconocida | No usar hasta validar D-01 | `product-contract.md` excluye proveedores; el tiempo de reposición no aparece en el DDL | D-01 | PENDIENTE |
| Precio, costo, SKU, unidad de medida | Ninguna identificada | Desconocida | No usar hasta validar D-01 | `product-contract.md` excluye SKU y precio; costo y unidad no aparecen en el DDL | D-01 | PENDIENTE |
| Cliente, destino, transportista | Ninguna identificada | Desconocida | No usar hasta validar D-02 y D-03 | `order-contract.md` excluye cliente y dirección; `distribution-contract.md` excluye direcciones y transportistas | D-02, D-03 | PENDIENTE |

Las dudas D-01 a D-05 están definidas en `docs/requirements-register.md` del backend, con
su responsable de validación.

## Bloqueos de contrato (no son datos)

Estos puntos no son campos de datos, sino decisiones del contrato backend–IA que también
condicionan qué datos se usarán. Se registran aquí para que no se confundan con datos
disponibles.

| Bloqueo | Evidencia | Duda de validación | Estado |
|---|---|---|---|
| Significado operativo de la salida `REVIEW` mencionada en RF-04 | `ai-service-contract.md`: "Not an approved contract" | D-05 | PENDIENTE |
| Campos de solicitud ("fecha e ítems" en RF-04) y su fuente de datos | `ai-service-contract.md`: Request **PENDING** | D-05 | PENDIENTE |

## Consecuencias para las tareas siguientes

- **[#21 Matriz de aptitud de datos](https://github.com/statick88/ai-service/issues/21):**
  puede evaluar faltantes y duplicados solo sobre los nueve campos disponibles; no hay
  registros reales para medir calidad observada.
- **[#11 Contrato del recomendador](https://github.com/statick88/ai-service/issues/11) y
  [#30 Sistema experto](https://github.com/statick88/ai-service/issues/30):** con los datos
  actuales solo es posible razonar sobre cantidades pedidas por producto y estado de
  distribución, sin stock ni tiempo. Una recomendación de abastecimiento basada en stock
  requiere resolver D-01 y D-05 antes de definir reglas o campos.
- **[#3 Preparación de datos](https://github.com/statick88/ai-service/issues/3):** no hay
  muestra autorizada de registros; la preparación reproducible necesitará datos de prueba
  documentados o una muestra autorizada por el responsable de datos.

## Verificación

Cada fila de "campos existentes" se puede comprobar en `createSchema()` de
`src/database/database.service.ts` del commit indicado. Cada fila "pendiente" se puede
comprobar por su ausencia en ese mismo DDL y en `docs/data-model-er.md`
(sección "Explicit limitations and open decisions").
