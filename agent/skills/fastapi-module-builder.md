# Skill: fastapi-module-builder

## Purpose

Build a complete, vertically-sliced FastAPI module (schemas → repository →
service → routes → tests → doc updates) for one feature area at a time
(e.g., categories, articles, versions), following the layered architecture
in `design/architecture.md`.

## When to Use

During `/implement-task` for any backend feature task (e.g., TASK-004
categories, TASK-005 articles, TASK-006 version history).

## Inputs

- The assigned task file (`tasks/TASK-###-*.md`).
- `design/api-design.md` (endpoint contracts for this module).
- `design/database-design.md` (entities/relationships this module touches).
- `design/security-design.md` (which roles may call which endpoints).
- Existing `backend/app/` structure (models, schemas, repositories,
  services, routes, tests already present).

## Steps

1. Define/extend Pydantic schemas in `backend/app/schemas/<module>.py` for
   request and response shapes matching `design/api-design.md` exactly
   (field names, optionality, status codes implied).
2. Implement repository functions in
   `backend/app/repositories/<module>_repository.py` for the required data
   access (CRUD, filters, pagination) — no business rules here, only
   queries.
3. Implement service functions in
   `backend/app/services/<module>_service.py` containing all business
   rules: permission-aware visibility, status-transition validation,
   transactional multi-step operations, and translation of domain errors
   (`NotFoundError`, `ForbiddenError`, `ConflictError`, etc.).
4. Implement routes in `backend/app/api/routes/<module>.py` that only:
   parse/validate input (via schemas), call the service, and map the result
   or a raised domain exception to an HTTP response. Attach
   `Depends(get_current_user)` / `Depends(require_role(...))` per
   `design/security-design.md`.
5. Register the new router in `backend/app/main.py` under the `/api/v1`
   prefix if not already wired.
6. Add Pytest tests in `backend/app/tests/test_<module>.py` covering the
   endpoint's happy path, permission-denied path(s), and edge
   cases/validation errors — referencing requirement/acceptance-criteria
   IDs.
7. Update `specs/006-requirement-traceability.md` statuses for the
   requirement IDs this module covers, based on actual test results.

## Outputs

- New/updated files across `schemas/`, `repositories/`, `services/`,
  `api/routes/`, and `tests/` for the module.
- Updated traceability statuses.

## Restrictions

- Do not place business/permission logic directly in route handlers.
- Do not bypass the service layer from a route (routes must not call
  repositories directly).
- Do not add endpoints not defined in `design/api-design.md` without
  flagging the addition for approval first.

## Validation Expectations

- `python -m pytest backend/app/tests/test_<module>.py -q` passes.
- `python -m ruff check backend` and `python -m ruff format --check backend`
  pass for all new/changed files.
- Every endpoint's actual response status codes match
  `design/api-design.md`.
