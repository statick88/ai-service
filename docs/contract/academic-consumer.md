# Consumidor Nest académico local: acuerdo y pruebas SELF, aceptación final pendiente

[#8](https://github.com/statick88/ai-service/issues/8) acuerda consumir la
[API académica #7](academic-api.md), no crear un contrato operativo ni un SLA.
Aprobación humana: «Autorizar el consumidor académico y sus pruebas» (central Engram
#2423, propuesta AI #2408). **Las pruebas SELF reportadas no equivalen a veredicto independiente, CI publicada o entrega.**

## Alcance y ownership

- Backend: provider Nest aislado, sin AppModule/autowiring, controlador público, DB,
  persistencia, configuración de producción ni credenciales. Solo su dueño escribe backend.
- AI: documentación y coordinación de evidencia; runtime #7, helpers #3/#5 y evaluador #6
  permanecen intactos. No se duplica cliente ni endpoint en Python.
- Su dueño reporta implementación en `src/academic/academic-client.service.ts`
  y `test/academic-client.http.e2e-spec.ts`, rama `feat/ai-8-academic-consumer`,
  [backend#187](https://github.com/statick88/backend/issues/187). Fuente Git final/entrega pendientes.
- Render/informes no autorizan CD, despliegue, red externa o uso operativo. El
  [contrato operativo](recommendation.md) conserva sus decisiones pendientes.

Cada ejecución requiere ownership y runner/red/setup documentados, no un Compose padre
ni localhost compartido por inferencia. El backend reporta ownership de ambos contenedores
C1 y su cleanup; el estado coordinado actual conserva ese owner para ambos contenedores
C1 corregidos. AI no inicia recursos ni accede al filesystem backend.
La ruta final está aprobada: un verificador del owner backend, sobre su workspace,
lee docs/ODD AI exclusivamente en GitHub público con repositorio y commit completo fijados.
Una denegación o herramienta/verificador no disponible detiene ese paso, sin retry ni sustitución.

## Contrato técnico del consumidor

Destino fijo del harness local, nunca derivado del payload. Petición
`POST /academic/prototype` con el snapshot sintético completo de #3/#5, sin campos nuevos.
Deadline **2000 ms**, sin redirects ni retries; es un parámetro de prueba, no garantía operativa.
No leer archivos `.env`, datos reales, tokens o claves; usar únicamente canarios sintéticos.

El pin coordinado vigente usa `status`, alineado al proveedor corregido que reporta
el owner backend. La aprobación original fijó outcomes y semántica; esta clave es la
concreción coordinada actual, no una atribución retroactiva de un literal al humano.
La versión anterior `864d82c` con `kind` permanece en el historial, no se reescribe.
Los campos `prototype.status` y `baseline.status` del productor permanecen intactos.

| Observación | Resultado del consumidor |
|---|---|
| HTTP200, registro completo válido, candidato | `{"status":"ok","record":<registro validado>}` |
| HTTP200, registro válido con ambos métodos abstain | `{"status":"abstain","record":<registro validado>}` |
| HTTP422 | `{"status":"invalid_input"}` |
| Deadline agotado | `{"status":"timeout"}` |
| Fallo de conexión o HTTP5xx | `{"status":"unavailable"}` |
| HTTP200 con JSON/esquema incompatible, o status inesperado | `{"status":"invalid_response"}` |

Validar el registro **entero** antes de devolver record: configuración `trained:false`,
entrada correspondiente al snapshot enviado, prototype y baseline completos con sus
campos/status/reasons del [diseño #4](../design/recomendador-academico.md).
No se valida solo uno de los métodos ni se presenta un registro parcial como éxito.
El 200 válido incluye la entrada: usar solo fixtures sintéticos.

Los errores no llevan record, valores del cuerpo remoto, URLs, headers o traces.
Los logs tampoco reflejan esos valores o canarios. No cambiar auth/permissions/guards
o lógica de negocio para hacer esta demostración.

## Casos y evidencia requerida

| Caso conocido | Expectativa | Evidencia |
|---|---|---|
| [Fixture válido](../../tests/fixtures/prepare-valid.json) | ok y [registro completo de referencia](../../tests/fixtures/academic-reference.json) | Al menos una llamada REAL del provider Node/Nest al Python actual |
| orders=[] y distributions=[] | abstain; ambos métodos con product_id=null, order_record_count=null, reason=no_order_records | Verificación del contrato, no recomendación inventada |
| [Fixture inválido](../../tests/fixtures/prepare-invalid.json) | HTTP422 / invalid_input | Sin record ni modificación del input |
| Stub HTTP propio retrasado más de2000ms | timeout | Un intento, sin retry ni resultado tardío presentado como éxito |
| Conexión rechazada o stub5xx | unavailable | Intento único, sin detalles remotos ni record |
| Stub200 malformado/incompleto/incompatible o status inesperado | invalid_response | Nunca éxito parcial; no seguir redirects |

Un stub que recibe una petición puede acreditar contador1. Una conexión rechazada
no puede acreditar una petición recibida por un servidor inexistente: registrar un
único intento del cliente y no inventar ese contador de servidor.

C1 requiere Node/Nest provider → Python real, sobre refs fijadas de ambos lados;
curl, un fetch genérico fuera de Nest o stubs no lo sustituyen. C2 usa servidores HTTP
locales propios para fallos y registros observados sin secretos; no confundirlos con
fallos reales del servicio Python. No reutilizar CI inbound Nest/PG como prueba de esta integración.

## Pruebas SELF históricas reportadas por el owner backend

Estas observaciones corresponden al candidato histórico indicado por sus blobs e imágenes,
no al working tree corregido posterior. No son una ejecución nueva de AI ni un veredicto independiente:

- Job58: exit0, 3/3 C1 en 6.347s; provider real en NestTestingModule → Python real,
  fixture original/registro completo, abstención y cuerpo inválido. Logs Python POST200/200/422,
  intento1 por llamada e input intacto; no derivar esos status del healthcheck.
- Misma imagen: C2 default, lint/types, 126 tests/14 suites y Nest build PASS.
  El modo literal `ACADEMIC_REAL_PYTHON=1` selecciona C1 sin fallback a stubs;
  default sigue C2, y un flag malformado se rechaza.
- Fuente Python: Git público `157f375b81b9b505e5651d8a8f76e59e2a47361c`,
  Dockerfile target runtime existente; no Compose development ni bind del app.
  Imagen `d3f36a99c946dd094cf81d10fb0b33404ae8af8d63b9fc1db8fefd41666f408f`.
- Imagen Node C1: `2e60e5edc55d6ac9f3047637a441905ed651f912e843cf29ba6f4999caf96971`.
  Python owned CID `69605e7b7438e8f5e2b18244c278ba28e49b904a3921d8250e9499d5abc46480`,
  network none/ports vacíos; Node compartió explícitamente ese namespace,
  origen fijo `http://127.0.0.1:8000`, ruta `/academic/prototype`.
- Ambos: uid1000/capdrop/no-new-privileges/read-only/tmpfs/límites de recursos,
  entorno controlado y HOME vacío, sin hostports/DB/archivos env.
  Node --rm y trap Python por CID/ownership reportaron cleanup completo; imágenes preservadas.
- Provider blob `c39837980e148c88c07daaf4f3b20c35928fb2a2` y test
  `34fe81f0e0ad2dbccf64c703a5e9954d0d0c3fc0` estables antes/después.
  Son blobs de workingtree: aún no sustituyen el commit Git final publicado.
- Launcher57 falló exit127 antes de Docker por una función Bash/timeout; se diagnosticó
  y corrigió solo el harness. No fue fallo de test ni intento del verificador.
  Job58 fue la primera ejecución efectiva de ese target C1.
  No se afirma HTTP500 real: los fallos controlados del consumidor siguen en C2.

## Estado del cliente corregido, todavía sin C1 actual

El owner reporta working tree con fachada `status` directa, sin adapter/remap ni
`expectedMethods`, ordenamiento de UUID, acumulación de counts o selección de winner.
El cliente valida esquema/config/input/PK-FK y los objetos de ambos métodos, no recalcula
el algoritmo del productor. Baseline count0, abstención y privacidad permanecen cubiertos.

- Provider blob `f43cd1a11059551e31f9d3ed053df523b3545b8d`; test
  `8abd1630c5f1cbbb2f00ebb08dbf19dbbc96f5aa`;
  doc backend `cb4d748660c3775af2c0374ee65044cac367f872`.
- RED63: 21 fallos por el cambio kind/status sobre la implementación anterior.
  GREEN64: exit0, foco21/21, full126/14 suites, lint/types/Nestbuild PASS y cleanup propio.
- Son pruebas SELF de ese working tree: aún faltan su commit completo corregido,
  imagen y ejecución C1 actuales. No rebautizar job58 o sus imágenes como prueba corregida.
- Runner existente: `test:ci=jest --runInBand`, Jest/ts-jest compila TS real;
  `ACADEMIC_REAL_PYTHON=1` selecciona los tres casos del testfile ya existente.
  No se presupone dist precompilado ni un CLI nuevo.

Antes de cualquier build C1, el owner debe acreditar contexto allowlisted derivado del
Dockerfile con archivos públicos del ref exacto. Revisar nombres para excluir rutas privadas
antes de leer contenido: nunca enviar raíz de worktree, archivo Git completo, archivos env,
keys o secretos al daemon. Si no se acredita el contexto seguro, detener ese paso.
El runtime existente de Python157 no cambia; sin Compose development, binds o puertos host.
Node comparte solo el namespace del FULL CID Python owned, en el mismo daemon confirmado
por ese ID, sin scans/hostnetwork/privilegios ni mounts del socket Docker.
Mantener readonly/capdrop/límites; no ampliar privilegios o guards para hacer pasar el harness.
El owner backend cierra Node antes de limpiar el namespace Python por sus CIDs creados.

La entrega backend sigue la nueva elección humana feature-branch-chain con tracker Draft:
childs revisables dentro de feature, sin integrar default hasta cliente y seguridad completos,
C1/C2 actuales, CI y un único veredicto independiente final. No inferir esa estrategia de #6.
Faltan fuentes/recibo final publicados, CI y adjudicación conjunta.
No leer logs temporales ajenos ni inventar comandos desde estos datos resumidos.

## Recibo pinneado y gates de aceptación final

Registrar antes de declarar cumplimiento:
1. Owner, rama y commits completos AI/backend, base e implementación/test/corpus usados.
2. Fuente documentada del runner y red, URL local exacta, puertos libres/ownership y
   comandos reales, sin lectura de secretos ni supuestos de localhost compartido.
3. Para C1: proceso Nest/proveedor real, destino Python real, request sintético y status/body
   completos recibidos, input intacto, resultados/exit y cleanup propio.
4. Para C2: caso/stub local, deadline, intentos/reintentos observados, status/cuerpo/salida/logs
   y ausencia de canarios o record en fallos.
5. Checks de ambos candidatos y veredicto independiente final **único** sobre acuerdo,
   implementación/tests backend y docs AI, con ruta readonly/permisos previamente acordados.
6. Integración/CI/postmerge de ambos lados antes de cerrar #8; Project queda central.

Estado actual: API7 de referencia en AI `157f375b81b9b505e5651d8a8f76e59e2a47361c`.
Hay C1/C2 SELF históricos y C2 del cliente corregido separados arriba; C1 corregido pendiente.
Commits finales/CI publicados,
veredicto independiente, integración/postmerge y cierre/Project de #8: **PENDIENTES**.
Risk:item2 para validación de respuesta remota/confidencialidad; el dueño del diff ejecutable
debe assess con escalate2/RDDoff, sin lifecycle. No duplicar verificador de documentos ni
reintentar la verificación congelada #17. #21/#30 y recursos ajenos se conservan.
