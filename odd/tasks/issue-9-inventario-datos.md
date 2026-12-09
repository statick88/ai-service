# Issue 9 inventario verificable de datos
Scope: Document only the data candidates for the supply recommender that exist in the current backend runtime DDL, plus the candidates that are absent, marked as pending. Documentation only: no code, schema, CI, service or contract changes. Do not invent data, fields, periodicity, metrics or business semantics.
Branch: docs/issue-9-inventario-datos; separate worktree `../ai-service-issue-9` and PR. Use `Refs #9`, never an automatic issue-closing reference.

## Specs
S1. Assignee decision (bryda119): work stays within issue #9 only.
S2. Issue #9 description: "Documentar fuentes, campos, periodicidad conocida y restricciones de uso para los datos candidatos del recomendador."
S3. Issue #9 acceptance: "El inventario registra fuente, campo, periodicidad conocida y restricción de uso de cada dato candidato."
S4. Issue #9 acceptance: "Los campos sin evidencia suficiente se marcan como pendientes, no como disponibles."

## Tasks
T1 | S2-S4 | bryda119: read issue #9, parent #2, epic #1 and the backend data evidence at commit b56996d14f2ce97b21503650fd64ce0b762fd99d; write docs/data/inventario-datos.md | done: nine DDL fields documented with source, type, use restriction and recommender relation; periodicity stated for all nine; absent candidates listed with source, periodicity, use restriction and validation doubt, all PENDIENTE | commit: this PR.
T2 | S1-S4 | bryda119: apply review feedback (DDL-first definition, single periodicity paragraph, `REVIEW` moved to contract blockers) and close the S3 gap on pending candidates | done | commit: this PR.
T3 | S1 | bryda119: run configured checks in the issue worktree and record results | done with a Windows-only limitation, see L5 | commit: this PR.
T4 | S1 | bryda119: commit, push and open PR with `Refs #9` only when bryda119 decides to publish; move the Project card to In Review at that point | in_progress | commit: this PR.

## Log
L1. Scope limited to issue #9 only. The project author requires moving the card before starting: issue #9 was assigned to bryda119 and its Project 9 Status set to In Progress before publishing anything.
L2. Evidence source: backend `src/database/database.service.ts` `createSchema()` at b56996d, cross-checked with backend `docs/data-model-er.md`, `docs/data-integrity-catalog.md`, `docs/requirements-register.md` and `docs/ai-service-contract.md`. The backend has only products, orders and distributions; inventory/stock and every timestamp are absent. Doubts D-01, D-02, D-03 and D-05 remain open.
L3. The first draft was written in the shared checkout before this worktree existed; it was never committed and was moved unchanged into this worktree. The main checkout was returned to a clean `main` equal to origin/main 1d9a961.
L4. No meaningful RED for passive documentation: no public deterministic behavior changes. Evidence is review of the artifact against the cited DDL, as the issue's "Evidencia futura" allows.
L5. Checks run in this worktree on Windows 11, Docker Engine 29.9.3, Compose project `ai-issue9-check`, all with `COMPOSE_DISABLE_ENV_FILE=1`: `docker compose -f compose.yaml config --quiet` exit 0; `python scripts/test_compose_contract.py` 4 tests OK, exit 0; `docker compose -p ai-issue9-check -f compose.yaml run --build --rm --no-deps ai-check` exit 1, only from ruff EXE002 on app/__init__.py, app/main.py and tests/test_health.py. Cause: git stores those files as 100644, but the Windows build context copies them as 755 into the image. Re-running the same ruff, mypy and pytest inside the same image after `chmod -x` on only those files passed (ruff clean, mypy clean, pytest 1 passed), exit 0. This failure predates and is unrelated to this change: `.dockerignore` excludes `docs/` and `odd/`, so the image content is identical to main. Linux CI is expected to pass on the PR head; that remains to be confirmed by the PR's CI. Fixing the Windows behavior is outside issue #9 and is not done here.
L6. Self-review against backend b56996d before publishing: controllers expose `/api/products`, `/api/orders` and `/api/distributions` (the draft said `/products` etc.; corrected in all nine rows); `MAX_QUANTITY = 2_147_483_647` confirmed in the orders controller; `package.json` has no scheduler/cron/queue dependency, supporting "no scheduled load"; each pending row now cites the exact contract exclusion or states that the field is absent from the DDL, instead of a generic "excluded" claim.
