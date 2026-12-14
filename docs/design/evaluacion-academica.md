# Evaluación de conformidad académica

[#6](https://github.com/statick88/ai-service/issues/6) compara el prototipo **no entrenado**
y su baseline contra los cinco oráculos conocidos del [diseño #4](recomendador-academico.md).
El corpus/oráculos están fuera de la lógica de selección, pero **no son independientes
del diseño ni un holdout**. No hay entrenamiento, generalización o validez operativa.

## Interfaz pública y ejecución

`python -m app.evaluate_academic` lee un manifiesto JSON por stdin. Usa exclusivamente
el comando fijo `[sys.executable, "-m", "app.academic_prototype"]`, sin shell, rutas de
comandos configurables ni lecturas externas. Helpers #3/#5 permanecen intactos.

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u1 -f compose.yaml build ai-check
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u1 -f compose.yaml run --rm -T --no-deps ai-check python -m app.evaluate_academic --help
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u1 -f compose.yaml run --rm -T --no-deps ai-check python -m pytest tests/test_academic_evaluation.py
```

U1 aporta evaluador/pruebas/protocolo. U2 incorpora el corpus versionado completo y
un reporte obtenido y repetido mediante esta interfaz, antes del candidato final.

El manifiesto tiene `version:1`, `configuration` (los seis campos del registro #5)
y exactamente cinco `cases` ordenados: `original`, `p2`, `tie`, `empty`, `invalid`.
Cada caso tiene `id`, `input` (snapshot sintético completo) y `expect`.
En los cuatro válidos, expect contiene `exit_code:0`, `prototype` y `baseline`, cada
uno con los cuatro campos completos del diseño. En invalid, contiene `exit_code:1`
y `errors`, lista no vacía de mensajes esperados. Ningún oráculo se obtiene del método
que se evalúa. En particular, P2 exige baseline P1/count0, no el conteo del prototipo.

## Aceptación fijada antes de ejecutar

| Conteo descriptivo | Exigido | Justificación |
|---|---|---|
| prototype_exact | 4 | Cuatro salidas válidas completas contra su propio oráculo |
| baseline_exact | 4 | Los mismos cuatro casos, contra el oráculo de la baseline |
| rejection_exact | 1 | Rechazo compartido previo, no inferencia exitosa |
| repeatability | 5 | Dos ejecuciones completas iguales por caso, incluida abstención/rechazo |

Se capturan exit/stdout/stderr reales; configuración/entrada y todos los campos de
salida deben coincidir sin coerción ni salida extra. Entrada intacta, sin persistencia.
No se omiten casos ni se cuentan errores como PASS. Cada proceso tiene timeout positivo
máximo 10 segundos (`--timeout`, por defecto 10). Error, timeout o exit inesperado
impiden la segunda ejecución de ese caso: no son reintentos. Los demás casos conservan
su evidencia, pero el conjunto falla.

Exit 0: solo conformidad global, reporte JSON determinista por stdout y stderr vacío.
Exit 1: reporte `failed` si existe incumplimiento, o stdout vacío y
`{"errors":["invalid_manifest"]}` por stderr si el manifiesto está incompleto/inválido.
Ambos JSON terminan en salto de línea. El reporte incluye configuración, casos,
entradas/oráculos, ejecuciones/streams, verificaciones individuales y conteos.
Nunca se declara éxito parcial, accuracy ML ni superioridad comercial.

## Corpus y reporte reales de U2

El [corpus versionado](../../tests/fixtures/academic-evaluation.json) materializa los cinco
casos/oráculos conocidos de #4; sus expectativas no se obtienen del selector evaluado.
No es un corpus independiente del diseño. El
[reporte real](../../tests/fixtures/academic-evaluation-report.json) es stdout íntegro
capturado de una evaluación pública y comparado byte a byte con otra evaluación completa.
Cada una ejecutó diez procesos (cinco casos por dos repeticiones); ninguna inferencia
se ejecutó exitosamente para el inválido, cuyo rechazo compartido es el oráculo.

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u2 -f compose.yaml build ai-check
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u2 -f compose.yaml run --rm -T --no-deps ai-check python -m app.evaluate_academic < tests/fixtures/academic-evaluation.json
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-issue6-u2 -f compose.yaml run --rm -T --no-deps ai-check python -m pytest tests/test_academic_corpus.py
```

Reporte capturado: 13893 bytes, SHA256
`ca004675d9227c9392a55872f0ef3864370e1756a3a3f681bd8b80e824738897`.
Conformidad observada: prototype_exact4/4, baseline_exact4/4, rejection_exact1/1,
repeatability5/5. Las pruebas reproducen y comparan el reporte completo, incluyendo
streams/errores, configuración, entrada, baseline count0 y abstención, sin leer historia Git.
El JSON compacto es la salida real del comando, no código o corpus minificado para
reducir presupuesto. Corpus (228 líneas) revisado como contenido autoral; reporte
machine-generated (1 línea/13893 bytes) informado por separado.
