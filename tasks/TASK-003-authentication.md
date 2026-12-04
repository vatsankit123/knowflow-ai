# TASK-003 — Authentication and Authorization

## 1. Task ID and Title

TASK-003 — Authentication (JWT login) and Backend RBAC Foundation

## 2. Objective

Implement password hashing, login, current-user retrieval, JWT issuance and
verification, and the `require_role(...)` dependency factory that every
later protected endpoint will use — establishing backend-enforced RBAC
before any business endpoint exists.

## 3. Requirement IDs

FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, SEC-001,
SEC-002, SEC-003.

## 4. Acceptance-Criteria IDs

AC-001, AC-002, AC-003 (fully verified in this task). This task also
establishes the `require_role` mechanism relied upon by AC-004 through
AC-010, which are verified end-to-end once TASK-004/005/006 add real
protected endpoints.

## 5. Design-Document References

- `design/security-design.md` §1 (JWT auth flow), §2 (RBAC enforcement
  flow and permission matrix), §3 (secret management), §6 (test-DB
  isolation reuse).
- `design/api-design.md` §2 (auth endpoints).

## 6. Dependencies

TASK-002 (users table and seeded demo users must exist to log in against).

## 7. Inputs

Seeded demo users from TASK-002, `design/security-design.md`.

## 8. Expected Outputs

- `POST /api/v1/auth/login` issues a valid, expiring JWT for a correct
  demo-user credential pair and rejects incorrect ones with a generic 401.
- `GET /api/v1/auth/me` returns the caller's identity for a valid token and
  401 otherwise.
- A reusable `require_role(*roles)` dependency returns 403 for a
  disallowed role.

## 9. Files Expected to be Created or Changed

```
backend/app/core/security.py
backend/app/core/permissions.py
backend/app/api/__init__.py
backend/app/api/dependencies.py
backend/app/api/routes/__init__.py
backend/app/api/routes/auth.py
backend/app/schemas/__init__.py
backend/app/schemas/auth.py
backend/app/schemas/user.py
backend/app/repositories/__init__.py
backend/app/repositories/user_repository.py
backend/app/services/__init__.py
backend/app/services/auth_service.py
backend/app/main.py                    (register auth router)
backend/app/tests/test_auth.py
backend/app/tests/test_permissions.py
```

## 10. Detailed Implementation Steps

1. `core/security.py`: `hash_password`, `verify_password` (pwdlib, or
   Passlib + `bcrypt==4.0.1` pinned — bcrypt≥4.1 breaks Passlib 1.7.4);
   `create_access_token(user_id, role, expires_minutes)` and
   `decode_access_token(token)` using `JWT_SECRET_KEY`/
   `ACCESS_TOKEN_EXPIRE_MINUTES` from `core/config.py`.
2. `core/permissions.py`: central role→allowed-action reference used by
   both `require_role` and later services (keeps the permission matrix in
   one place, not duplicated per module).
3. `schemas/auth.py` / `schemas/user.py`: `LoginRequest`, `TokenResponse`,
   `CurrentUserResponse` matching `design/api-design.md` exactly.
4. `repositories/user_repository.py`: `get_by_email`, `get_by_id`.
5. `services/auth_service.py`: `authenticate(email, password)` — same
   generic 401 (`AuthenticationError`) for unknown email, wrong password,
   or `is_active=false`; never reveal which case occurred.
6. `api/dependencies.py`: `get_current_user(token)` (decodes JWT, loads
   user via repository, raises 401 on missing/invalid/expired token or
   unknown user) and `require_role(*roles)` factory (raises 403 if
   `current_user.role` not in `roles`).
7. `api/routes/auth.py`: `POST /auth/login`, `GET /auth/me`; register the
   router under `/api/v1` in `main.py`.
8. Log successful/failed login attempts (email + outcome only — never
   password or hash) per NFR-007/SEC-008.
9. Add `test_permissions.py` with a throwaway, test-module-local protected
   route (defined only inside the test file, mounted on a fresh `FastAPI()`
   test app) to unit-test `require_role` in isolation, without depending on
   business endpoints that do not exist yet.

## 11. Required Tests

- `test_auth.py::test_valid_login_ac001` (TEST-001)
- `test_auth.py::test_invalid_password_returns_401_ac002` (TEST-002)
- `test_auth.py::test_inactive_user_login_rejected` (TEST-003)
- `test_auth.py::test_current_user_with_valid_token_ac003` (TEST-004)
- `test_auth.py::test_current_user_missing_or_expired_token_ac003` (TEST-005)
- `test_permissions.py::test_protected_route_without_token_returns_401` (TEST-006)
- `test_permissions.py::test_require_role_rejects_disallowed_role_403` (TEST-007)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_auth.py app/tests/test_permissions.py -q
.\..\agent\hooks\verify-backend.ps1
```

## 13. Required Skills

- `agent/skills/rbac-security-reviewer.md` — self-check the auth/RBAC
  implementation against the permission matrix before marking this task
  done.
- `agent/skills/acceptance-test-generator.md` — used to write
  AC-001/002/003-referenced tests.

## 14. Out-of-Scope Items

- Category/article/version/agent endpoints (later tasks) — `require_role`
  is proven here only via a throwaway test route.
- Frontend login page (TASK-008).
- Enterprise identity-provider integration (documented future improvement
  only).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| `bcrypt` version mismatch with Passlib breaks hashing | Pin `bcrypt==4.0.1` in `requirements.txt` alongside `passlib[bcrypt]` (or use `pwdlib`, which doesn't have this issue). |
| JWT secret falls back to a weak default in a way that's forgotten | `.env.example` placeholder is obviously fake; `core/config.py` can log a startup warning (not an error) if the default is still in use outside tests. |
| Generic 401 message accidentally differs between failure cases, enabling user enumeration | Single shared `AuthenticationError` raised for all three failure cases, mapped to one fixed message by the global exception handler. |

## 16. Definition of Done

- All required tests pass.
- `require_role` correctly returns 403 for a disallowed role and 401 for
  no/invalid/expired token, proven by `test_permissions.py`.
- No password, hash, or JWT value appears in logs or responses.
- `agent/skills/rbac-security-reviewer.md` checklist completed with no
  unresolved Critical/High findings for this task's scope.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-004 until the human director approves.
