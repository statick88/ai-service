# Ten-issue AI development cycle
Scope: Sequential queue #17, #18, #11, #10, #22, #23, #24, #26, #19, #28; dependency readiness is not business approval. Preserve #21 owned by bryda119 and PR #31.
Branch: ci/issue-17-pr-check-contract from 1d9a961f09105fd2834d280ec683b610d2b595f2; one focused PR per issue; delivery strategy ask-on-risk; first slice forecast <350 authored lines. Runner: Docker Compose ai-check plus public workflow/Compose contract scripts.

## Specs
S1. User: "tomemos 5 issues de este repositorio, actualizar el backlog, luego segun vamos avanzando uno por uno lo pasas a progress y cada que se finaliza pasa a review, si pasa las pruebas pasa a done, analiza el ciclo de desarrollo de backend y frontend que es el mismo que vas a ir trabajando para cada issue, consulta engram server de eestos proyectos para que entiendas el ritmo de trabajo y a trabajar"
S2. User: "incluye ci en ia-services para cada pr que enviemos"
S3. #17: "Verifica análisis estático del servicio IA y publica su estado en el PR."
S4. #17: "El fallo aporta registros para diagnóstico y no obtiene secretos de PR no confiables."
S5. #17: "No despliega modelos ni servicios."
S6. #18: "Ejecuta pruebas de solicitud válida, inválida y error controlado que el proyecto declare."
S7. #18: "Una prueba fallida bloquea el check y registra evidencia para una sugerencia de corrección."
S8. #18: "Los comandos se resuelven desde el manifiesto real futuro."
S9. #11: "El contrato define las entradas, la salida y la explicación disponible para recomendaciones de abastecimiento."
S10. #11: "Cada campo de salida corresponde a información acordada y no a una métrica no aprobada."
S11. #10: "La transformación produce entradas del recomendador desde campos autorizados y registra cada cambio aplicado."
S12. #10: "Los datos no utilizables se tratan según la regla documentada sin inventar valores."
S13. #22: "Las pruebas usan registros conocidos con nulos, duplicados y formatos inválidos."
S14. #22: "La salida preparada permite comprobar inclusión, exclusión y transformación esperadas."
S15. User: "actualizar el backlog con 5 issues mas,y vamos trabajando con el ciclo que hemos iniciado"
S16. #23: "Los casos deterministas relacionan entradas conocidas con salidas esperadas."
S17. #23: "Un caso incompleto o no utilizable deja explícito el resultado controlado esperado."
S18. #24: "Las pruebas de inferencia usan entradas conocidas y verifican formato, orden y contenido permitido de cada recomendación."
S19. #24: "Una entrada incompleta o no utilizable devuelve el comportamiento controlado documentado, no una recomendación inventada."
S20. #26: "Las pruebas FastAPI cubren solicitud válida, cuerpo inválido y fallo controlado de inferencia."
S21. #26: "El fallo de inferencia no expone detalles internos ni simula una recomendación exitosa."
S22. #19: "Ejecuta la comparación de modelo y línea base sobre entradas documentadas por el proyecto."
S23. #19: "Detecta resultado faltante, no ejecutado o inconsistente como prueba no aprobada."
S24. #19: "No fija métricas, umbrales ni datos no aprobados."
S25. #28: "Las pruebas cubren entrada incompleta, datos no utilizables y resultado no disponible."
S26. #28: "Ninguno de esos casos devuelve una recomendación presentada como válida."
S27. User: "todos los pr psaan por review hasta pasar el CI"
S28. User: "si hay mas deveopers que envian PR estos llegan a review, es nuestro trabajo revisarlos de acuerdo a las reglas y las pruebas necesarias para pasar a done"

## Tasks
T1 | S1-S5 | delegated writer (context backstop): protect unconditional per-PR CI with stdlib public workflow contract tests, run them in verify, document actual scope, collect existing green and controlled failing PR evidence | in_progress | Risk: item 5 (CI enforcement); commit pending.
T2 | S1-S2,S6-S8 | pending readiness: #18 valid health exists, but declared invalid/controlled-error API cases and observed failing-test PR evidence require confirmation; no inference contract invented | blocked: needs declared API scope/error cases from maintainer; commit none.
T3 | S1-S2,S9-S10 | #11 contract | blocked: needs agreed data fields and response/explanation semantics from maintainer/domain owners; Angular types are not approval; commit none.
T4 | S1-S2,S11-S12 | #10 transformation | blocked: needs authorized input fields/sample and invalid-data policy; commit none.
T5 | S1-S2,S13-S14 | #22 cleaning tests | pending after T4; no fixtures/business rules invented | commit none.
T6 | S1-S2,S15-S17 | #23 deterministic design cases | pending after T3; no expected outputs invented | commit none.
T7 | S1-S2,S15,S18-S19 | #24 deterministic model tests | blocked: needs implemented model #12 and approved cases; commit none.
T8 | S1-S2,S15,S20-S21 | #26 FastAPI inference contract tests | blocked: needs implemented endpoint #14 and approved contract/error semantics; commit none.
T9 | S1-S2,S15,S22-S24 | #19 evaluation CI | blocked: needs evaluation artifact #13/#25, approved comparison inputs and baseline; commit none.
T10 | S1-S2,S15,S25-S26 | #28 recommendation limits | blocked: needs executable validation #16 and approved unavailable-result behavior; commit none.

## Log
L1. User original: "tomemos 5 issues de este repositorio, actualizar el backlog, luego segun vamos avanzando uno por uno lo pasas a progress y cada que se finaliza pasa a review, si pasa las pruebas pasa a done, analiza el ciclo de desarrollo de backend y frontend que es el mismo que vas a ir trabajando para cada issue, consulta engram server de eestos proyectos para que entiendas el ritmo de trabajo y a trabajar"
L2. User addition: "incluye ci en ia-services para cada pr que enviemos"
L3. Engram backend1721 confirms one issue per worktree/branch, checks, exact-head PR CI, protected delivery, receipt before cleanup; frontend1748 requires truthful final Project audit. These are precedent, not transferred merge authority. Latest coordination/readbacks pin IA main1d9a961 clean, health-only; PR31 remains open, inventory not integrated. Preserve issue21 assigned bryda119/InProgress (explorer reported Todo incorrectly; authoritative gh Project readback confirms InProgress).
L4. Read-only explorer mxfne97c-3-vbhf found fewer than five executable issues. Queue selects five existing microtasks, not five fabricated capabilities. Only #17 immediately ready. #18/#11/#10 require explicit missing inputs; #22 follows #10. Do not mark blocked work Done, close parent issues, approve business choices, or configure branch protection from CI code.
L5. Existing CI already runs on all pull_request events with no paths filter, read-only contents, immutable checkout and persist-credentials:false; Compose config, Compose contracts, Ruff/strict mypy/pytest, isolated runtime health and failure logs/cleanup. Preserve every existing check and security boundary. Add bounded regression coverage for per-PR invocation and fail-closed checks, not a new CI framework or dependencies. No meaningful production RED: the change is CI contract coverage/enforcement; observe a RED contract test for its missing CI invocation before wiring GREEN. Controlled red PR evidence must be explicitly labeled, removed before final review, and never merged. Do not add deployments, pull_request_target, write permissions, secrets, credentials, or external data.
L6. First slice must pass writer checks, parent spotcheck, independent Risk5 verification, native ASSESS and offered review/consent route if reviewDue, and exact-head remote CI. PR publication is covered by current session standing permission for scoped implementation; merge remains separate under repository policy. No native consent or approved receipt may be inferred.
L7. User addition: "actualizar el backlog con 5 issues mas,y vamos trabajando con el ciclo que hemos iniciado". Added existing #23/#24/#26/#19/#28 with exact AC, not new issues or fabricated readiness. All five Project cards read Backlog. Dependency links identify #12/#14/#16 evaluation prerequisites outside this queue; these remain real blockers, not permission to silently implement additional features.
L8. Writer mxfnlzmd-4-jllh completed bounded source changes (workflow invocation + stdlib script + README). RED missing invocation exit1; GREEN5 workflow contracts,4 Compose contracts, Docker Ruff/mypy/pytest1pass+existing1warning; diffcheck0. Parent spotcheck5tests PASS. ASSESS unassessable because intended untracked files not declared; explicit escalation item5 requires independent verifier, no native verdict/lineage created. Remote green/failing CI still pending; #17 NOT complete.
L9. User clarification: "todos los pr psaan por review hasta pasar el CI". Every published PR/card stays In Review while exact-head CI is pending/failing; final green alone never fabricates native approval or merge. Fresh target statick88/ai-service: default main, strict required verify with admins enforced, no mandatory peer approvals. No settings changes or bypass. Target only exposes default labels, not Gentle-AI-specific status/type labels; do not invent approval labels or claim their existence. Use nonclosing Refs #17. Temporary explicitly named lint-failure probe may be committed on this PR solely to observe real failing Ruff, then removed before final verification/review; never merge the probe or call its CI green.
L10. User clarification: "si hay mas deveopers que envian PR estos llegan a review, es nuestro trabajo revisarlos de acuerdo a las reglas y las pruebas necesarias para pasar a done". Incoming contributor PRs follow the same exact-head CI, acceptance and regression review; review responsibility is not permission to fabricate approval, change authors' scope, or merge with failing checks. Existing PR31 documentary review is recorded separately; no new delivery assumed.
L11. Source commit669a448 contains130 authored lines, preserves all baseline checks. Initial commit whitespace check detected an extra final blank line in this tracker; corrected before successful commit, no tests weakened. Additional-five backlog comments running as job3; do not replay on uncertain completion.
