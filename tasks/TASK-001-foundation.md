# TASK-001 — Foundation

## 1. Task ID and Title

TASK-001 — Project Foundation (backend skeleton, config, health check)

## 2. Objective

Stand up a runnable FastAPI skeleton with configuration, logging, CORS,
global exception handling, and a `/health` endpoint confirming database
connectivity — with no business models or endpoints yet — so every later
task has a consistent base to build on.

## 3. Requirement IDs

NFR-001 (local execution), NFR-004 (maintainability — layered skeleton),
NFR-010 (two-day scope discipline), SEC-004 (secret management via env
vars), SEC-005 (CORS), SEC-006 (safe error handling scaffold), NFR-007
(logging configured from the start).

## 4. Acceptance-Criteria IDs

No AC-### is dedicated to foundation alone. This task satisfies the
project-level completion criteria "FastAPI starts locally," "SQLite
connects successfully," and "Swagger UI is available" from the master
brief, which are prerequisites for every later AC.

## 5. Design-Document References

- `design/architecture.md` §2 (module boundaries), §5 (cross-cutting
  concerns: config, logging, exceptions, CORS), §6 (why not microservices).
- `design/security-design.md` §3 (secret management), §4 (CORS), §5 (safe
  error handling).
- `design/decisions/ADR-001-modular-monolith.md`.

## 6. Dependencies

None — this is the first implementation task.

## 7. Inputs

Approved `specs/001`..`006`, all `design/*.md`, `AGENTS.md`, `CLAUDE.md`.

## 8. Expected Outputs

- `uvicorn app.main:app --reload` runs from `backend/` without error.
- `GET /health` returns 200 with `{status, database, version}` and no
  secrets/paths/stack traces.
- `GET /docs` (Swagger UI) renders.
- Repository root has `.gitignore` and an initial `README.md` stub.

## 9. Files Expected to be Created or Changed

```
knowflow-ai/.gitignore
knowflow-ai/README.md                 (initial stub — full content in TASK-010)
backend/requirements.txt
backend/pyproject.toml
backend/.env.example
backend/run.py
backend/app/__init__.py
backend/app/main.py
backend/app/core/__init__.py
backend/app/core/config.py
backend/app/core/logging_config.py
backend/app/core/exceptions.py
backend/app/database/__init__.py
backend/app/database/session.py
backend/app/tests/__init__.py
backend/app/tests/conftest.py          (minimal: app/client fixtures only)
backend/app/tests/test_health.py
backend/data/.gitkeep
```

## 10. Detailed Implementation Steps

1. Create the `backend/` folder tree per `design/architecture.md` (empty
   `__init__.py` files as needed for packages not yet populated).
2. `core/config.py`: Pydantic `BaseSettings` reading `DATABASE_URL`,
   `JWT_SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ALLOWED_ORIGIN`,
   `AI_SIMILARITY_THRESHOLD`, `LLM_ENABLED`, `LLM_API_KEY` (optional) from
   environment, with safe local-dev defaults documented in `.env.example`
   (placeholder values only, never real secrets).
3. `core/logging_config.py`: configure Python `logging` (console handler,
   INFO level default) called once from `main.py` startup.
4. `core/exceptions.py`: define empty-but-ready domain exception base
   classes (`AppError`, `NotFoundError`, `ForbiddenError`, `ConflictError`,
   `ValidationError`) to be used by later tasks; register a global FastAPI
   exception handler in `main.py` that maps `AppError` subclasses to JSON
   error responses and catches all other exceptions into a generic 500
   without leaking internals (SEC-006).
5. `database/session.py`: SQLAlchemy engine/`SessionLocal` pointed at
   `sqlite:///backend/data/knowflow.db` (path built with `pathlib`, not a
   hardcoded separator), `get_db()` FastAPI dependency generator.
6. `main.py`: create the FastAPI app, configure `CORSMiddleware` with
   `allow_origins=[settings.CORS_ALLOWED_ORIGIN]`, mount the exception
   handler, log startup, and implement `GET /health` that runs a trivial
   `SELECT 1` through `get_db()` to report `database: "connected"` or
   `"unavailable"`, plus a static `version` string — no DB file path, no
   stack trace.
7. Write `requirements.txt` (fastapi, uvicorn, sqlalchemy, pydantic,
   pydantic-settings, python-jose or pyjwt, pwdlib or passlib+bcrypt==4.0.1,
   scikit-learn, pytest, httpx, ruff) and `pyproject.toml` (ruff config).
8. Write `.env.example` with placeholder values and comments.
9. Write repository-root `.gitignore` per `design/security-design.md` /
   SEC-004 (`.env`, `*.db`, `.venv/`, `venv/`, `__pycache__/`,
   `.pytest_cache/`, `.ruff_cache/`, `node_modules/`, `frontend/dist/`,
   coverage output).
10. Write an initial `README.md` stub (title, one-paragraph description,
    "full documentation coming in TASK-010").
11. Add `backend/app/tests/conftest.py` with a `TestClient` fixture
    (no database-dependent fixtures yet — those are added in TASK-002).
12. Add `backend/app/tests/test_health.py` asserting `GET /health` returns
    200 and `database == "connected"`.

## 11. Required Tests

- `test_health.py::test_health_reports_ok` — corresponds to planned
  `TEST-046` in the traceability matrix.

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests -q
uvicorn app.main:app --reload   # manual check: GET /health, GET /docs
```

`agent/hooks/verify-backend.ps1` can be run after this task completes (it
will now find `backend/` and execute for the first time).

## 13. Required Skills

- `agent/skills/fastapi-module-builder.md` — applied partially here to
  establish the layered skeleton (config/logging/exceptions/session) that
  every later module will plug into; no feature module exists yet.

## 14. Out-of-Scope Items

- Database models, migrations, seed data (TASK-002).
- Any business endpoint (auth, categories, articles, versions, agent).
- Frontend scaffold (TASK-008).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| SQLite path breaks on a non-Windows contributor machine | Build the path with `pathlib.Path(__file__).resolve()` relative joins, never a hardcoded `\\` or `/` literal. |
| `.env.example` accidentally contains a real-looking secret | Use obviously-fake placeholder values (e.g., `changeme-local-dev-secret`) and review before commit. |
| Health check silently swallows a real DB error | `SELECT 1` failure must flip `database` to `"unavailable"` and log the exception server-side (not in the response body). |

## 16. Definition of Done

- `uvicorn` starts without error; `/health` returns `database: "connected"`.
- `/docs` renders Swagger UI.
- `ruff format --check`, `ruff check`, and `pytest app/tests -q` all pass.
- `.gitignore` present at repo root covering all required patterns.
- No secret values committed anywhere in the diff.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-002 until the human director approves.
