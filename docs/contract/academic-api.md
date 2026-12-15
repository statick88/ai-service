# API académica local, no operativa

Contrato técnico aprobado de [#7](https://github.com/statick88/ai-service/issues/7):
[aclaración de alcance](https://github.com/statick88/ai-service/issues/7#issuecomment-7724746037).
`POST /academic/prototype` ejecuta el prototipo **no entrenado** de #5 sobre snapshots
sintéticos. No es contrato operativo de abastecimiento ni acuerdo con un consumidor backend operativo.
El [acuerdo académico local #8](academic-consumer.md) es separado; incluye pruebas SELF reportadas por backend; su aceptación final y entrega permanecen pendientes.

## Entrada y respuesta

Enviar JSON con exactamente `products`, `orders` y `distributions`, arrays completos
de los nueve campos del [validador #3](../data/preparacion-sintetica.md).
UUID/PK/FK/tipos/límites se validan allí, sin modificar ese helper. No se agrega
stock, semántica de demanda, campos de modelo ni política de negocio.
OpenAPI (`/openapi.json`) documenta forma/campos; no reemplaza la validación estructural.

| Caso | HTTP | Cuerpo JSON |
|---|---|---|
| Snapshot válido | 200 | Registro #5: `configuration`, `input`, `prototype`, `baseline`; `trained:false` en configuración |
| Sin orders, snapshot válido | 200 | Ambos métodos `abstain`, product_id/count null, reason=no_order_records |
| Infracción estructural | 422 | `{"errors":[mensajes/rutas del validador]}`, sin valores del cuerpo |
| JSON malformado | 422 | `{"errors":["invalid_json"]}` |
| Fallo interno inesperado | 500 | `{"errors":["academic_processing_failed"]}`, sin detalles ni resultado parcial |

Para abstenerse sin romper FK, vaciar también distributions. Cada método conserva
sus cuatro campos/reasons del [diseño #4](../design/recomendador-academico.md), incluido
baseline count0 en su caso. El
[registro de referencia](../../tests/fixtures/academic-reference.json) muestra el 200
completo del fixture válido; no hay modelo aprendido ni entrenamiento.

El router lee JSON directamente y devuelve errores locales; no utiliza el 422 por
defecto que podría reflejar input, ni instala handlers globales. El fallo inesperado registra solo el evento fijo `Academic processing failed`, sin
payloads ni tracebacks. GET /health exacto200/statusok, unknown404 y POST /health405 se conservan.

## Probar solo en loopback

Elegir un puerto libre; no detener procesos ajenos. Ejemplo con 18087:

```bash
COMPOSE_DISABLE_ENV_FILE=1 AI_SERVICE_PORT=18087 docker compose -p ai-issue7-runtime -f compose.yaml up --build --wait --wait-timeout 180 ai-service
curl --fail-with-body -H 'Content-Type: application/json' --data-binary @tests/fixtures/prepare-valid.json http://127.0.0.1:18087/academic/prototype
curl --fail-with-body -H 'Content-Type: application/json' --data-binary @tests/fixtures/prepare-invalid.json http://127.0.0.1:18087/academic/prototype
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue7-runtime -f compose.yaml down --remove-orphans
```

El curl inválido espera HTTP422 y exit22, no una solicitud exitosa. Los tests funcionales
usan TestClient y no se denominan HTTP real; una comprobación con servidor/loopback se
informa separadamente, con su puerto y cleanup. Ejecutar los checks Docker habituales
descubre las pruebas nuevas sin cambiar CI/Compose/dependencias.

El 200 incluye la entrada recibida: **solo fixtures sintéticos, nunca datos reales ni
credenciales**. Es un límite del alcance autorizado, no un guard que detecte datos reales.
Sin auth/CORS/debug nuevos, DB, persistencia, subprocess ni evaluación de corpus por
request. No publicar red externa o Render. El [contrato operativo](recommendation.md)
permanece pendiente y #30 no se desbloquea.
