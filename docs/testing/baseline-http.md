# Baseline HTTP regression checks

The health-only baseline has three complementary checks: one unit test, three
FastAPI functional tests, and three standalone HTTP integration tests. They
cover only the declared HTTP baseline: `GET /health` returns `200` with
`{"status":"ok"}`, an unknown route returns `404`, and `POST /health` returns
`405` with `Allow: GET`.

## Quick path

1. Run the immutable container check for the unit and functional tests.
2. Start this repository's Docker service on an explicit loopback port.
3. Run the standalone host integration script against that same port.

```sh
COMPOSE_DISABLE_ENV_FILE=1 AI_SERVICE_PORT=18018 docker compose -p ai-baseline-http run --build --rm --no-deps ai-check
COMPOSE_DISABLE_ENV_FILE=1 AI_SERVICE_PORT=18018 docker compose -p ai-baseline-http up --build --wait --wait-timeout 180 ai-service
AI_SERVICE_PORT=18018 PYTHONDONTWRITEBYTECODE=1 python3 integration/test_health_http.py
```

The integration command requires `AI_SERVICE_PORT` to be explicitly numeric
and always targets `127.0.0.1`; it never falls back to another port, host, or
service. It uses Python's standard-library `urllib` against the running
Uvicorn service, rather than `TestClient` or mocks.

## What each check proves

| Check | Location | Scope |
| --- | --- | --- |
| Unit | `tests/test_health_unit.py` | Calls the public `health()` function and checks its exact dictionary. |
| Functional | `tests/test_health.py` | Uses FastAPI `TestClient` for the success, missing-route, and disallowed-method HTTP responses. |
| Integration | `integration/test_health_http.py` | Sends real loopback HTTP requests to the standalone Docker service and confirms health remains available after each rejected request. |

The `ai-check` image copies `tests/` but does not contain `integration/` or a
running service, so the standalone integration script is intentionally not run
inside that check container. The check image has no host source mount; rebuild
it after changing test sources. This is service-level HTTP coverage, not a
frontend/backend, PostgreSQL, or end-to-end test.

All Compose commands must set `COMPOSE_DISABLE_ENV_FILE=1` so an implicit
`.env` file is never loaded.
