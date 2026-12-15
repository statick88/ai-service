# Consumidor Nest académico local: acuerdo aprobado, ejecución pendiente

[#8](https://github.com/statick88/ai-service/issues/8) acuerda consumir la
[API académica #7](academic-api.md), no crear un contrato operativo ni un SLA.
Aprobación humana: «Autorizar el consumidor académico y sus pruebas» (central Engram
#2423, propuesta AI #2408). **Este acuerdo no acredita una implementación ni C1/C2 ejecutados.**

## Alcance y ownership

- Backend: provider Nest aislado, sin AppModule/autowiring, controlador público, DB,
  persistencia, configuración de producción ni credenciales. Solo su dueño escribe backend.
- AI: documentación y coordinación de evidencia; runtime #7, helpers #3/#5 y evaluador #6
  permanecen intactos. No se duplica cliente ni endpoint en Python.
- Superficies backend propuestas por su dueño: `src/academic/academic-client.service.ts`
  y `test/academic-client.http.e2e-spec.ts`. No se afirman existentes ni rama asignada.
- Render/informes no autorizan CD, despliegue, red externa o uso operativo. El
  [contrato operativo](recommendation.md) conserva sus decisiones pendientes.

Antes de levantar recursos, confirmar rama/orden actual del dueño y leer las fuentes
documentadas de sus runners/red/setup. No asumir un Compose padre ni que localhost de
un contenedor sea el del otro. La ruta read-only del verificador final debe acordarse
con políticas/permisos de ambos repositorios antes de ejecutarlo.

## Contrato técnico del consumidor

Destino fijo del harness local, nunca derivado del payload. Petición
`POST /academic/prototype` con el snapshot sintético completo de #3/#5, sin campos nuevos.
Deadline **2000 ms**, sin redirects ni retries; es un parámetro de prueba, no garantía operativa.
No leer archivos `.env`, datos reales, tokens o claves; usar únicamente canarios sintéticos.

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

## Recibo pinneado y gates, todavía pendientes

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
Rama/orden backend, harness, implementación, C1 real, C2 y veredicto final: **PENDIENTES**.
Risk:item2 para validación de respuesta remota/confidencialidad; el dueño del diff ejecutable
debe assess con escalate2/RDDoff, sin lifecycle. No duplicar verificador de documentos ni
reintentar la verificación congelada #17. #21/#30 y recursos ajenos se conservan.
