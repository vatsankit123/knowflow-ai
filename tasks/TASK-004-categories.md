# TASK-004 — Categories

## 1. Task ID and Title

TASK-004 — Category Management (ADMIN-only mutation, logical deactivation)

## 2. Objective

Implement the full category module (list/create/get/update/deactivate)
with ADMIN-only mutation enforced server-side, logical deactivation instead
of physical deletion, and the inactive-category assignment guard that
TASK-005 will reuse for articles.

## 3. Requirement IDs

FR-009, FR-010, FR-011, FR-012, FR-013, FR-014.

## 4. Acceptance-Criteria IDs

AC-004 (ADMIN creates category succeeds), AC-005 (EDITOR create-category
forbidden). AC-004/005 are also the first end-to-end proof that TASK-003's
`require_role` works against a real business endpoint.

## 5. Design-Document References

- `design/api-design.md` §3 (categories endpoint table).
- `design/database-design.md` §2.2 (categories table, deactivation
  behavior).
- `design/security-design.md` §2.1 (permission matrix row: manage
  categories = ADMIN only).

## 6. Dependencies

TASK-002 (categories table), TASK-003 (`get_current_user`,
`require_role`).

## 7. Inputs

Seeded categories from TASK-002 (for list-endpoint manual verification).

## 8. Expected Outputs

- ADMIN can create/update/deactivate categories; EDITOR/VIEWER receive 403
  on mutation endpoints.
- Any authenticated user can list active categories and fetch one by ID.
- Duplicate category name returns 409; missing ID returns 404.

## 9. Files Expected to be Created or Changed

```
backend/app/schemas/category.py
backend/app/repositories/category_repository.py
backend/app/services/category_service.py
backend/app/api/routes/categories.py
backend/app/main.py                    (register categories router)
backend/app/tests/test_categories.py
```

## 10. Detailed Implementation Steps

1. `schemas/category.py`: `CategoryCreate`, `CategoryUpdate` (all fields
   optional), `CategoryResponse` matching `design/api-design.md` §3.
2. `repositories/category_repository.py`: `list_active()`, `get_by_id()`,
   `get_by_name()`, `create()`, `update()`.
3. `services/category_service.py`:
   - `create_category()` — ADMIN only (enforced at the route level via
     `require_role("ADMIN")`); raises `ConflictError` (409) on duplicate
     `name`.
   - `update_category()` — ADMIN only; same duplicate-name guard on rename.
   - `deactivate_category()` — sets `is_active=false`; never deletes the
     row.
   - `assert_category_assignable(category_id)` — a reusable helper
     (raises `ConflictError` if the category is missing or inactive) that
     TASK-005's article service will call on create/update/publish.
4. `api/routes/categories.py`: wire the five endpoints from
   `design/api-design.md` §3 with the correct `Depends(require_role(...))`
   placement (list/get = any authenticated; create/update/deactivate =
   ADMIN only).
5. Register the router in `main.py`.

## 11. Required Tests

- `test_categories.py::test_admin_creates_category_ac004` (TEST-008)
- `test_categories.py::test_editor_forbidden_from_creating_category_ac005` (TEST-009)
- `test_categories.py::test_admin_deactivates_category` (TEST-010)
- `test_categories.py::test_list_returns_only_active_categories` (TEST-011)
- `test_categories.py::test_inactive_category_rejected_on_assignment` (TEST-012)
- `test_categories.py::test_duplicate_category_name_returns_409` (TEST-013)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_categories.py -q
.\..\agent\hooks\verify-backend.ps1
```

## 13. Required Skills

- `agent/skills/fastapi-module-builder.md` — primary skill for this task
  (first full schema→repository→service→route→test vertical slice).
- `agent/skills/rbac-security-reviewer.md` — verify ADMIN-only mutation is
  enforced server-side, not just hidden in the (not-yet-built) frontend.
- `agent/skills/acceptance-test-generator.md` — for AC-004/AC-005 tests.

## 14. Out-of-Scope Items

- Article-to-category integration (consumed in TASK-005).
- Physical deletion of categories (explicitly never implemented).
- Category management frontend UI (TASK-008).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Inactive-category guard only checked on create, not update | `assert_category_assignable()` is a single shared function called from both create and update paths, verified by `test_inactive_category_rejected_on_assignment`. |
| Deactivation accidentally implemented as a hard delete | Service method name (`deactivate_category`, not `delete_category`) and test assert the row still exists with `is_active=false` afterward. |

## 16. Definition of Done

- All required tests pass; AC-004/AC-005 tests explicitly named and green.
- ADMIN-only enforcement confirmed server-side via `rbac-security-reviewer`
  skill with no unresolved Critical/High findings.
- `ruff`/`pytest` validation commands pass.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-005 until the human director approves.
