# Skills Usage Record

This file records **actual** usage of the reusable skill guides defined
under `agent/skills/`, as they are genuinely invoked during implementation.
No entry is added until a skill has actually been followed during a task.

## Current Status

As of **2026-12-03** (TASK-006 / Version History complete), two of the
four skills have been used:

| Skill | Defined | First Used | Used In Task(s) | Outcome |
|---|---|---|---|---|
| `fastapi-module-builder` | ✅ 2026-12-02 | ✅ 2026-12-02 | TASK-001, TASK-002, TASK-003, TASK-004, TASK-005, TASK-006 | Skeleton + data layer + auth layer + categories + articles + version history established; pytest 78/78 passed, ruff format/check passed |
| `rbac-security-reviewer` | ✅ 2026-12-02 | ✅ 2026-12-02 | TASK-003, TASK-004, TASK-005 | No Critical/High findings in any task; one Low finding in TASK-004 (case-insensitive duplicate-name check is application-level, not an atomic DB constraint); one informational coverage note in TASK-005 (a few role/status GET combinations share tested code paths rather than having dedicated unit tests). Not re-run for TASK-006: the versions endpoints reuse the identical `require_role(ADMIN, EDITOR)` route-level pattern already reviewed for articles. |
| `grounded-retrieval-builder` | ✅ 2026-12-02 | — (not yet) | — | — |
| `acceptance-test-generator` | ✅ 2026-12-02 | — (not yet) | — | — |

No other application code has been implemented yet beyond
TASK-001/002/003/004/005/006, so the remaining skill has had no
opportunity to be applied.

## How This File Will Be Updated

Each time a skill is actually followed during `/implement-task` or
`/review`, an entry will be appended below with:

- Date
- Task ID the skill was used for
- A one-line summary of what the skill produced/found
- Whether validation (tests/lint/build) passed afterward

This file must never claim a skill was used in a task where it was not
actually followed — consistent with `AGENTS.md` §4 ("do not claim a feature
works without testing it" / "never claim tools were used that were not
used").

## Usage Log (append-only, chronological)

### 2026-12-02 — `fastapi-module-builder` — TASK-001 (Foundation)

- Used to establish the layered backend skeleton: `app/core` (config,
  logging, exceptions), `app/database` (SQLAlchemy engine/session), and
  `app/main.py` (FastAPI instance, CORS, exception handlers, `/` and
  `/health` endpoints) — no business routers yet, per TASK-001 scope.
- Validation actually executed afterward: `pip check` (no broken
  requirements), `ruff format --check` (12 files, pass after one
  `pyproject.toml` exclude-list fix and one auto-reformat), `ruff check`
  (all checks passed), `pytest app/tests -q` (2 passed), a live `uvicorn`
  run with manually verified `GET /`, `GET /health` (database="connected"),
  and `GET /docs` (200, Swagger UI), plus `agent/hooks/verify-backend.ps1`
  and `agent/hooks/verify-repository.ps1` (both PASS).
- Outcome: **Passed.** No test or lint failure occurred; the only issues
  found (a Ruff config exclude-list bug, and one unformatted file) were
  fixed and re-verified before being reported as passing.

### 2026-12-02 — `fastapi-module-builder` — TASK-002 (Database)

- Used to build the SQLAlchemy 2.x typed-mapping data layer: `app/models/`
  (`User`, `Category`, `Tag`, `Article`, `ArticleVersion`), `app/database/base.py`,
  `app/database/init_db.py`, `app/database/seed.py`, and `app/core/tags.py`,
  plus 6 new tests in `app/tests/test_database.py` and an extended
  `db_session` fixture in `app/tests/conftest.py`.
- Validation actually executed afterward: `ruff format --check`/`ruff
  check` (both clean after fixing 2 unformatted files, 18 `F821` forward-
  reference errors via `TYPE_CHECKING` imports, 1 import-sort issue, and 2
  targeted `UP042` suppressions), `pytest app/tests -q` (8 passed, after
  fixing 2 tests whose `pytest.raises` block did not wrap the
  flush-triggering duplicate-insert call), `python -m app.database.init_db`
  and `python -m app.database.seed` (run twice, confirmed idempotent via
  direct SQLite inspection — 3 users/5 categories/5 articles both times,
  bcrypt-hashed passwords confirmed), and `agent/hooks/verify-backend.ps1`
  / `agent/hooks/verify-repository.ps1` (both PASS).
- Outcome: **Passed.** All issues found during validation (formatting,
  lint, two test-logic bugs, one deprecation warning) were fixed and
  re-verified before being reported as passing.

### 2026-12-02 — `fastapi-module-builder` — TASK-003 (Authentication)

- Used to build the vertically-sliced auth module: `app/schemas/auth.py` +
  `app/schemas/user.py`, `app/repositories/user_repository.py`,
  `app/services/auth_service.py`, `app/api/dependencies.py`
  (`get_current_user`, `require_role`), `app/api/routes/auth.py`
  (`POST /auth/login`, `GET /auth/me`, registered under `/api/v1` in
  `main.py`), plus `app/core/security.py` (hashing/JWT) and
  `app/core/permissions.py`. Added `app/tests/test_auth.py`,
  `app/tests/test_permissions.py` (throwaway test-local route per the
  task's own step 9), and `app/tests/test_cors.py` (closing the
  SEC-005/TEST-048 gap carried forward from TASK-001/TASK-002).
- Validation actually executed afterward: `ruff format --check`/`ruff
  check` (clean after fixing 3 unformatted files), `pytest app/tests -q`
  (first run: 2 failures in `test_permissions.py` because the throwaway
  test-local FastAPI app lacked `AuthenticationError`/`ForbiddenError`
  exception handlers, causing 500s instead of 401/403 — fixed by
  registering the same handlers on the test-local app; re-run: **21
  passed**), `agent/hooks/verify-backend.ps1` / `verify-repository.ps1`
  (both PASS), a live `uvicorn` run with manually verified
  `POST /api/v1/auth/login` (valid → 200 with token + no
  `password_hash`; invalid → 401), `GET /api/v1/auth/me` (valid token →
  200; no token → 401), and CORS preflight checks (configured origin →
  200 with matching header; unconfigured origin → 400, no header).
- Outcome: **Passed.** All issues found during validation (formatting,
  one test-infrastructure bug) were fixed and re-verified before being
  reported as passing.

### 2026-12-02 — `rbac-security-reviewer` — TASK-003 (Authentication)

- Used after implementation to independently verify RBAC enforcement:
  enumerated the only two protected surfaces that exist at this point in
  the project (`GET /auth/me` via `Depends(get_current_user)`; the
  throwaway `/admin-only` test route via `Depends(require_role(...))`)
  and confirmed both are enforced server-side via FastAPI dependencies,
  never only in frontend code (no frontend code exists yet in this
  project). Confirmed `require_role` returns 403 (not 401) for an
  authenticated-but-disallowed role (`test_require_role_rejects_
  disallowed_role_403`) and 401 for a missing token
  (`test_protected_route_without_token_returns_401`). Confirmed no route
  or schema anywhere in the codebase returns `password_hash`
  (`UserResponse` schema has no such field; asserted explicitly in
  `test_auth.py`).
- All other rows of `design/security-design.md`'s permission matrix
  (category management, article create/edit/publish/archive, version
  history, Ask Knowledge Agent) could not be evaluated because those
  endpoints do not exist yet (explicitly out of scope for TASK-003 per
  its own "Out-of-Scope Items" section) — recorded as a scope boundary,
  not a finding.
- Outcome: **No Critical/High findings** for TASK-003's actual scope.

### 2026-12-02 — `fastapi-module-builder` — TASK-004 (Categories)

- Used to build the first full vertical slice end-to-end:
  `schemas/category.py` (`CategoryCreate`/`CategoryUpdate`/
  `CategoryResponse`), `repositories/category_repository.py`
  (`list_active`, `get_by_id`, `get_active_by_id`,
  `get_by_name_case_insensitive`, `create`, `save`),
  `services/category_service.py` (`list_active_categories`,
  `get_active_category`, `assert_category_assignable`,
  `create_category`, `update_category`, `deactivate_category`), and
  `api/routes/categories.py` (five endpoints, registered under `/api/v1`
  in `main.py`). Added `app/tests/test_categories.py` (18 tests) and a
  `RequestValidationError` → 400 handler in `main.py` to match
  `design/api-design.md`'s documented "400 invalid input" contract.
- Validation actually executed afterward: `ruff format --check`/`ruff
  check` (clean after fixing 2 unformatted files and 1 unsorted-import
  error), `pytest app/tests -q` (**39 passed**, no failures),
  `agent/hooks/verify-backend.ps1` / `verify-repository.ps1` (both PASS),
  a live `uvicorn` run with manually verified category list/create/
  duplicate-reject/update/deactivate/post-deactivation-list-absence via
  real HTTP requests using seeded demo accounts, and direct `sqlite3`
  inspection confirming the deactivated row still exists
  (`is_active=0`, not deleted).
- Outcome: **Passed.** All issues found during validation (2 formatting
  files, 1 import-sort issue) were fixed and re-verified before being
  reported as passing.

### 2026-12-02 — `rbac-security-reviewer` — TASK-004 (Categories)

- Used after implementation to independently verify RBAC enforcement:
  enumerated all five category endpoints and confirmed each carries the
  dependency required by `design/security-design.md`'s permission matrix
  row "Manage categories = ADMIN only" — `GET /categories` and
  `GET /categories/{id}` use `Depends(get_current_user)` only (any
  authenticated role); `POST`/`PATCH`/`DELETE /categories[/{id}]` use
  `Depends(require_role(UserRole.ADMIN))`. Confirmed via direct reading of
  `api/routes/categories.py` (not documentation or frontend — no frontend
  exists yet). Confirmed a missing category ID and an existing-but-inactive
  category ID both resolve to the same HTTP 404 (no existence leak).
  Confirmed `test_editor_and_viewer_cannot_update_category` and
  `test_editor_and_viewer_cannot_deactivate_category` both assert 403 for
  EDITOR and VIEWER, and that these are passing tests, not just code
  inspection.
- **One Low finding:** duplicate-name rejection
  (`get_by_name_case_insensitive`) is an application-level SQL query
  executed before the row is inserted/renamed, not an atomic database
  constraint — two concurrent requests with different-case names could in
  theory race past the check before either commits. Assessed as
  acceptable for this single-process local hackathon demo; not fixed in
  this task, recorded as a residual limitation in
  `evidence/development-log.md`.
- Outcome: **No Critical/High findings** for TASK-004's actual scope; one
  Low finding (race-condition edge case) recorded and accepted as-is for
  this project's scope.

### 2026-12-02 — `fastapi-module-builder` — TASK-005 (Articles)

- Used to build the full article module: `schemas/article.py`
  (`ArticleCreate`/`ArticleUpdate`/`ArticleListItem`/`ArticleDetail`/
  `ArticleDeleteResponse`), `repositories/article_repository.py`
  (`get_or_create_tags`, `create`, `save`, `get_by_id`, `list_articles`
  with role-intersected status filtering, category/tag/search filters,
  whitelisted sorting, pagination), `services/article_service.py`
  (`create_article`, `list_articles`, `get_article`, `update_article`,
  `publish_article`, `archive_article`, `soft_delete_article`), and
  `api/routes/articles.py` (all 7 endpoints, registered under `/api/v1`
  in `main.py`). Added `ARTICLE_VISIBLE_STATUSES` to `core/permissions.py`.
  Added `app/tests/test_articles.py` (27 tests) and extended
  `app/tests/test_permissions.py` with 5 article-specific 403 tests
  against the real app.
- Validation actually executed afterward: `ruff format --check`/`ruff
  check` (clean after fixing 2 files with long lines), `pytest app/tests
  -q` (**71 passed** — all passed on the first run, no test-logic bugs
  found this phase), `agent/hooks/verify-backend.ps1` /
  `verify-repository.ps1` (both PASS), a live `uvicorn` run executing the
  full required 12-step article lifecycle (create DRAFT → VIEWER blocked
  → EDITOR publishes → VIEWER can see/open → search/tag/category filters
  → ADMIN archives → VIEWER/EDITOR blocked, ADMIN can still see → ADMIN
  soft-deletes → absent from results) via real HTTP requests, confirmed
  via the server's own access log, and direct `sqlite3` inspection
  confirming the soft-deleted row still exists with `is_deleted=1` and
  correct `published_by`/`published_at`/`archived_by`/`archived_at`
  values.
- Outcome: **Passed.** All issues found during validation (2 formatting
  files) were fixed and re-verified before being reported as passing.

### 2026-12-02 — `rbac-security-reviewer` — TASK-005 (Articles)

- Used after implementation to independently verify RBAC enforcement and
  the ADR-002 404-vs-403 rule: enumerated all 7 article endpoints and
  confirmed each carries the correct route-level dependency
  (`create`/`edit`/`publish` = `require_role(ADMIN, EDITOR)`;
  `archive`/`delete` = `require_role(ADMIN)` only; `list`/`get` = any
  authenticated, with role-based status visibility enforced inside
  `services/article_service.py`/`repositories/article_repository.py`
  rather than at the route-decorator level — confirmed by reading the
  route and service/repository source directly, not from documentation).
  Confirmed a VIEWER or EDITOR reaching a restricted article through any
  code path (`GET`, `PATCH`, `publish`, `archive`) receives the same
  generic `"Article not found."` 404, never a differentiated message that
  would confirm the article's existence or true state. Confirmed
  `FR-037`'s soft-delete exclusion is an unconditional filter applied
  identically regardless of caller role (not a role-conditional check).
  Confirmed `sort_by` is whitelist-validated in the service layer before
  being passed to `getattr()` in the repository, and that the `search`
  filter uses SQLAlchemy's parameterized `.like()`, not raw string
  concatenation (no SQL-injection surface).
- **No Critical/High findings.** One **informational** coverage note (not
  a finding): a few individual role/status `GET` combinations (e.g.
  EDITOR viewing a `PUBLISHED` article in isolation) aren't each asserted
  by their own dedicated unit test, but are exercised by the same shared
  `allowed_statuses_for()` code path already covered by other passing
  tests, and were additionally confirmed during the live manual HTTP run.
- Outcome: **No Critical/High findings** for TASK-005's actual scope; one
  informational test-coverage note recorded, not a security gap.

### 2026-12-03 — `fastapi-module-builder` — TASK-006 (Version History)

- Used to build the version-history slice: `schemas/version.py`
  (`ArticleVersionResponse`), `repositories/version_repository.py`
  (`create_snapshot`/`list_versions`/`get_version`),
  `services/version_service.py` (`snapshot_and_apply()` single-transaction
  helper; `list_versions`/`get_version`), `api/routes/versions.py` (both
  endpoints), registered in `main.py`; refactored
  `services/article_service.py` to wrap `update_article`/
  `publish_article`/`archive_article` through `snapshot_and_apply()`.
  Added `app/tests/test_versions.py` (7 tests).
- Validation executed: `ruff format`/`ruff check` (clean after 1 file
  reformatted), `pytest app/tests -q` (**78 passed**, confirming no
  regression in the 71 pre-existing tests after the article-service
  refactor), `agent/hooks/verify-backend.ps1` / `verify-repository.ps1`
  (both PASS). Rollback behavior verified using a real production failure
  path (invalid `category_id` on `PATCH` raising mid-mutator) rather than
  an artificial test double, confirmed against the database: zero
  `article_versions` rows and unchanged `version_number` after the 409.
- Outcome: **Passed.**

### 2026-12-08 — `rbac-security-reviewer` — TASK-009 (whole backend)

- Followed the skill's checklist by reading every route file, the dependency
  guards and the article/version/agent services; produced the endpoint x role
  matrix in `evidence/review-report.md` section 1 and mapped each row to a
  passing test. No Critical/High findings; Medium and Low items recorded.
- Outcome: **Passed.** (Applied by hand as a checklist; not a native skill.)

### 2026-12-08 — `grounded-retrieval-builder` — TASK-009 (end-to-end checklist)

- Checked `retrieval_service` and `agent_service` against the checklist:
  PUBLISHED-and-not-deleted index source, no answer map, threshold, read-only,
  no-LLM operation; each point tied to a passing test. Found M-1 (non-atomic
  index swap under concurrency), recorded but not changed.
- Outcome: **Passed with one Medium note.**

### 2026-12-08 — `acceptance-test-generator` — TASK-009

- Compared AC-001..AC-032 with the test suite. AC-032, SEC-006 and SEC-001/SEC-008
  had no direct tests; added `test_journey.py`, `test_error_handling.py` and
  `test_security_controls.py`. AC-006..AC-021 are covered by tests that carry
  `TEST-###` IDs rather than `AC-###`; mapped by reading them (see
  `evidence/requirement-results.md`).
- Validation executed: `pytest app/tests -q` **99 passed**.
- Outcome: **Passed.**

