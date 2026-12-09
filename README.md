# AI Service

A Docker-first FastAPI baseline for the Proyecto Integrador. `GET /health` returns exactly `{"status":"ok"}`. Recommendations, trained models, datasets, BI calculations, databases, and NestJS integration are not implemented by this service.

## Get a development checkout

Use Git, a running Docker Engine, and Docker Compose v2 with `up --wait`. The container-first commands below require no host Python, Node.js, or package-manager installation. Run them from this repository's root.

For the existing fork-based contribution workflow, start from published `main`:

```bash
git clone https://github.com/<your-account>/ai-service.git
cd ai-service
git remote add upstream https://github.com/statick88/ai-service.git
git fetch upstream main
git worktree add ../ai-service-my-change -b feat/my-change upstream/main
cd ../ai-service-my-change
```

Replace `<your-account>` with your GitHub account. If your team assigns `dev` instead, use its exact published ref or an explicitly supplied maintainer snapshot. Do not assume `dev` exists, silently substitute a different base, or overwrite an existing worktree.

## Quick path: check, start, verify

Choose a unique lower-case project name and a free loopback port. These are examples, not reserved resources; do not stop an unrelated process to free a port.

```bash
export COMPOSE_PROJECT_NAME=ai-service-my-change
export AI_SERVICE_PORT=18001

docker version
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml config --quiet
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml run --build --rm --no-deps ai-check
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml up --build --wait --wait-timeout 180 ai-service
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml ps ai-service
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml exec -T ai-service python -c '
from urllib.request import urlopen
with urlopen("http://127.0.0.1:8000/health", timeout=5) as response:
    assert response.status == 200
    assert response.read() == b"{\"status\":\"ok\"}"
'
```

The host URL in this example is `http://127.0.0.1:18001/health`; container port `8000` never changes. Keep the same project and port exports for every command in this shell. The final command checks real HTTP inside the container, not the host port. Optionally, a host with `curl` can check the published port:

```bash
curl --fail "http://127.0.0.1:${AI_SERVICE_PORT}/health"
```

A successful response is exactly:

```json
{"status":"ok"}
```

Every Compose command here disables implicit `.env` loading with `COMPOSE_DISABLE_ENV_FILE=1`. Never read, copy, or supply credentials, add `env_file`, or mount private files to make startup work.

## Runtime and dependency boundaries

| Target | Behavior | When to rebuild |
| --- | --- | --- |
| Compose `ai-service` / Docker `development` | Uvicorn reload; only `./app` is bind-mounted read-only; host publishing is loopback-only. | Application edits reload. Rebuild after changing dependencies or image inputs. |
| Compose `ai-check` / Docker `check` | No host source mounts; app and tests are copied into the image. | Rebuild after source or test changes; the check command above uses `--build`. |
| Docker `runtime` | Immutable app copy, no reload mount. | Rebuild after application or dependency changes. |

Python `3.12.16` is pinned in the Dockerfile. `requirements.txt` and `requirements-dev.txt` pin runtime and check dependencies; preserve their version agreement and the runtime build's `pip check`. There is no Python package-build step. Keep the allowlist and final private-file exclusions in `.dockerignore` intact.

## Local QA: three complementary categories

The full `ai-check` command runs Ruff, strict mypy, and **four pytest tests: one unit and three functional tests**. It does not run the standalone real-HTTP integration runner.

| Category | Existing public interface / runner | What it checks |
| --- | --- | --- |
| Unit: 1 test | `tests/test_health_unit.py` calls `health()` directly. | The exact baseline dictionary. |
| Functional: 3 tests | `tests/test_health.py` uses FastAPI `TestClient`. | `GET /health` → 200, unknown route → 404, `POST /health` → 405 with `Allow: GET`; JSON/content type and preserved health. |
| Integration: 3 tests | `integration/test_health_http.py` uses standard-library HTTP against Uvicorn. | Real loopback status, content type, exact bodies, method header, and preserved health after rejection. |

For focused unit or functional checks, use the existing check image after the full rebuild above:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml run --rm --no-deps ai-check python -m pytest -q tests/test_health_unit.py
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml run --rm --no-deps ai-check python -m pytest -q tests/test_health.py
```

With the same owned runtime still running, the Docker-only integration command streams the existing runner into its Python interpreter. Nothing is copied into the check image and no new source mount is added:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml exec -T \
  -e AI_SERVICE_PORT=8000 -e PYTHONDONTWRITEBYTECODE=1 \
  ai-service python - < integration/test_health_http.py
```

`AI_SERVICE_PORT=8000` above applies only to the process inside the service container. The shell's exported host port remains unchanged. This is real TCP/HTTP to Uvicorn, not `TestClient` or a mock, but it does not exercise the host port mapping.

If host Python 3 is already available, the original standalone invocation checks that published host port instead:

```bash
AI_SERVICE_PORT="$AI_SERVICE_PORT" PYTHONDONTWRITEBYTECODE=1 python3 integration/test_health_http.py
```

The runner requires an explicit numeric port in `1..65535`, always targets `127.0.0.1`, and rejects missing/invalid ports rather than falling back to another service. It requires exactly three successful tests without skips. See [the baseline HTTP testing guide](docs/testing/baseline-http.md) for the original host-based recipe and detailed boundaries.

These categories cover only the health/HTTP baseline. They do not prove inference errors, model quality, data semantics, PostgreSQL, browser routing, or a frontend → backend → AI flow. An availability smoke alone is not the three-category gate. Applicable unit, functional, and integration evidence must pass for the actual candidate before a PR proceeds; previous snapshots' results are historical, not a new run or an automatic pass for another candidate.

### Optional coordinated stack

The [canonical backend local-QA guide](https://github.com/statick88/backend/blob/dev/docs/local-qa.md) is a separately coordinated `dev` publication target. Use it only once that ref and guide are published and accessible, or a maintainer supplies an explicit matching snapshot. Until then, these standalone instructions remain usable; the crosslink is not proof that a three-repository setup or product integration is available.

## Troubleshooting and safe cleanup

For a bounded startup diagnosis, inspect only your project:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml logs --no-color --tail 80 ai-service
```

Stop on a registry authentication denial and ask the operator to authenticate through their approved process; never read or provide credentials. On address-pool exhaustion, coordinate resource ownership with the operator rather than changing subnets or daemon configuration automatically. A port conflict requires choosing a free host port, not stopping another task's service.

When finished, inspect and remove only resources you started for this project:

```bash
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml ps
COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml down
```

Do not use `down -v`, delete persistent volumes, run global cleanup or `prune`, or touch another worktree's runtime. Parallel worktrees must have distinct project names and host ports.

## Pull requests and existing CI

The existing contribution route is a branch in your fork → upstream `main`, linked to the relevant issue. Private upstream repositories require maintainer-granted fork/PR access. Coordinated `dev` publication is a separate maintainer decision, not permission supplied by these commands.

The [published CI workflow](.github/workflows/ci.yml) runs on pull requests, pushes to `main`, and manual dispatch. It validates Compose and its development contract, runs lint/types/unit/functional checks, starts the runtime with a bounded health wait, and runs the **three real HTTP integration tests** against its explicit host port. It prints bounded failure logs and cleans up only its own project. Required merge checks and review permissions are separate repository settings; a local pass does not grant merge authority.

The development Compose contract also has an optional host standard-library command, `COMPOSE_DISABLE_ENV_FILE=1 python3 scripts/test_compose_contract.py`; it needs host Python and is already run by CI. This is a configuration-contract check, not a substitute for runtime or integration tests.

Project tracking: <https://github.com/users/statick88/projects/9>.
