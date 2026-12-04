# Development Rules

## Scope and workflow

- Work from a clean branch based on `origin/main`; preserve unrelated local changes.
- Follow the tracked ODD task document before changing behavior. Keep implementation, tests, and documentation in the same reviewable slice.
- Use test-first development: observe RED, implement the smallest change, then verify focused and complete checks.
- Do not invent training data, model quality, metrics, recommendation explanations, or product outcomes. Mark unavailable, incomplete, and unvalidated information explicitly.

## AI service boundaries

- Keep FastAPI request and response contracts typed and validated at the boundary.
- Treat model input and external data as untrusted. Invalid input must not reach inference.
- Separate contract design, inference implementation, evaluation, and NestJS integration into independently testable slices.
- Do not expose a recommendation as valid when it fails its agreed contract.

## Verification

Use the repository's containerized verification commands:

```sh
COMPOSE_DISABLE_ENV_FILE=1 python3 scripts/test_compose_contract.py
COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-check-local run --build --rm --no-deps ai-check
```

The repository uses pinned requirements files, not `uv.lock`. Do not disable checks or weaken assertions to obtain a pass.

## Git and delivery

- Use Conventional Commit messages for reviewable work units.
- Never force-push, reset, clean, publish, deploy, change repository visibility, or alter branch protection without explicit authorization.
- Pushes and pull requests remain a human decision. Record verified work and remaining blockers in the relevant GitHub Project item.
