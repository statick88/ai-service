# Ejecutar el prototipo académico no entrenado

[#5](https://github.com/statick88/ai-service/issues/5) implementa el
[diseño sintético aprobado de #4](recomendador-academico.md): conteo de registros y
baseline por UUID. **No es aprendizaje ni modelo entrenado.** La
[aclaración humana de alcance](https://github.com/statick88/ai-service/issues/5#issuecomment-7710655137)
conserva el cuerpo histórico y delimita C1/C2 al prototipo académico autorizado.
No API, datos reales, demanda ni validez operativa o contrato backend.

## Reproducir sin Python en el host

Desde la raíz, reconstruir después de cambios de fuente o fixtures:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue5-check -f compose.yaml build ai-check
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue5-check -f compose.yaml run --rm -T --no-deps ai-check python -m app.academic_prototype --help
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue5-check -f compose.yaml run --rm -T --no-deps ai-check python -m app.academic_prototype < tests/fixtures/prepare-valid.json
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue5-check -f compose.yaml run --rm -T --no-deps ai-check python -m app.academic_prototype < tests/fixtures/prepare-invalid.json
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue5-check -f compose.yaml run --rm -T --no-deps ai-check python -m pytest tests/test_academic_prototype.py
```

El ejemplo inválido termina con exit 1, deliberadamente; no es una ejecución exitosa.
Los diagnósticos Docker no son los streams del comando Python.

## Contrato de la CLI técnica, no HTTP

Se lee el snapshot completo por stdin. El validador existente de
[#3](../data/preparacion-sintetica.md) se llama **sin modificarlo**.
No se transforma ni escribe la entrada, ni se persiste estado.

| Caso | Exit | stdout | stderr |
|---|---|---|---|
| Válido | 0 | Un registro JSON determinista con salto final | Vacío |
| Sin orders, lote válido | 0 | Mismo registro, ambos resultados abstain | Vacío |
| Inválido | 1 | Vacío, sin registro exitoso ni resultado parcial | JSON errors del validador con salto final |

El registro contiene:
- `configuration`: design_version=academic-count-v1, prototype=highest_synthetic_order_record_count,
  baseline=smallest_synthetic_product_uuid, tie_break=canonical_uuid_ascending,
  validation=synthetic-snapshot-v1 y trained=false.
- `input`: snapshot sintético completo, valores y orden de filas conservados.
- `prototype` y `baseline`: los cuatro campos exactos del diseño #4, incluidas
  explicación reason, abstención y conteo cero de la ficha elegida por la baseline.

No timestamps, aleatoriedad, fitting, parámetros aprendidos ni acceso a red/base.
Comparar UUID canónicos evita depender del orden/caso de las cadenas; el ID emitido
conserva el de la ficha de entrada. Quantity se valida pero no determina el conteo.

## Registro real y criterios de aceptación

`tests/fixtures/academic-reference.json` es stdout capturado de una ejecución real
de la CLI sobre `prepare-valid.json`, comparado byte a byte con una segunda ejecución
antes de incorporarlo. No es un resultado redactado a mano. Las pruebas vuelven a
ejecutar la interfaz pública y comparan registro completo, configuración/entrada/salidas,
exit/stderr y entrada intacta; no consultan historia Git.

C1: implementación determinista del diseño aprobado, con cinco oráculos de #4
(original, P2 con baseline count0, empate, abstención y rechazo), más comprobaciones
de UUID canónico y de que cantidad no equivale a número de registros.
C2: registro real anterior y comando/versiones de configuración explícitos permiten
repetir una ejecución de referencia. Esto no acredita entrenamiento ni evaluación
de un modelo aprendido; tampoco mejora comercial, datos reales o sistema experto #30.
