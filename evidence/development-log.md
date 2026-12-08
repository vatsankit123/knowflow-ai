# Development Log

This log records real, dated progress through the KnowFlow AI
specification-first agentic development lifecycle. Every entry reflects
work actually completed and approved — no phase is logged before it has
been both executed and explicitly approved by the human director.

---

## Phase 0 — Intent

**Date:** 2026-12-02
**Status:** Completed and approved.

- Inspected the VS Code workspace (`c:\Users\AN20696793\Desktop\MiniWiki`,
  empty at the time) before creating anything.
- Confirmed no pre-existing `knowflow-ai/` project existed, avoiding any
  overwrite risk.
- Created `specs/001-project-intent.md` only, per the Phase 0 restriction
  (no code, no dependencies, no database).
- Human director reviewed and explicitly approved the intent document.

**Files created:** `specs/001-project-intent.md`

---

## Phase 1 — Specification

**Date:** 2026-12-02
**Status:** Completed and approved.

- Authored functional requirements (`FR-001`..`FR-043`), non-functional/
  security/AI-grounding requirements (`NFR-001`..`NFR-011`,
  `SEC-001`..`SEC-009`, `AI-001`..`AI-010`), Given/When/Then acceptance
  criteria (`AC-001`..`AC-032`), explicit assumptions/scope boundaries, and
  the initial requirement traceability matrix.
- No application code, dependencies, or database artifacts were created.
- Human director reviewed and explicitly approved all five specification
  documents.

**Files created:**
`specs/002-functional-requirements.md`,
`specs/003-non-functional-requirements.md`,
`specs/004-acceptance-criteria.md`,
`specs/005-assumptions-and-scope.md`,
`specs/006-requirement-traceability.md`

---

## Phase 2 — Design

**Date:** 2026-12-02
**Status:** Completed and approved.

- Authored architecture, database, API, security, and AI-retrieval designs,
  each explicitly mapped back to requirement IDs, with Mermaid diagrams for
  high-level architecture, request lifecycle, article-publication flow,
  entity relationships, authentication flow, RBAC enforcement flow, and the
  Ask-AI sequence.
- Authored four ADRs: modular monolith (ADR-001), restricted-article-access
  404 behavior (ADR-002), local TF-IDF retrieval as the default AI backend
  (ADR-003), and `localStorage` JWT storage for the hackathon (ADR-004).
- Updated `specs/006-requirement-traceability.md` to link real design
  documents/ADRs instead of only planned names; validation statuses
  remained `Not Started` (no code yet).
- Human director approved Phase 2, and additionally approved four specific
  design decisions prior to Phase 3: (1) ~500–1000 character
  paragraph/heading-based TF-IDF chunking, (2) configurable similarity
  threshold to be tuned during AI-retrieval implementation, (3) HTTP 404 for
  EDITOR or VIEWER directly requesting an ARCHIVED article, with ADMIN
  retaining direct access, and (4) `localStorage` JWT storage for this local
  hackathon prototype, with secure HTTP-only cookies / Microsoft Entra ID
  documented as the production alternative.

**Files created:**
`design/architecture.md`, `design/database-design.md`,
`design/api-design.md`, `design/security-design.md`,
`design/ai-retrieval-design.md`,
`design/decisions/ADR-001-modular-monolith.md`,
`design/decisions/ADR-002-restricted-article-access.md`,
`design/decisions/ADR-003-local-retrieval.md`,
`design/decisions/ADR-004-browser-token-storage.md`

**Files changed:** `specs/006-requirement-traceability.md`

---

## Phase 3 — Agentic Setup

**Date:** 2026-12-02
**Status:** Completed and approved (including the Factory correction below).

- Authored `AGENTS.md` (tool-independent source of truth) and `CLAUDE.md`
  (Claude-Sonnet-specific working instructions referencing `AGENTS.md`).
- Authored six reusable command guides (`/specify`, `/design`,
  `/plan-task`, `/implement-task`, `/review`, `/verify`) as Markdown
  workflow equivalents, since native slash-command support was not
  confirmed available in this VS Code integration.
- Authored four reusable skill guides (`fastapi-module-builder`,
  `rbac-security-reviewer`, `grounded-retrieval-builder`,
  `acceptance-test-generator`), each with inputs, steps, outputs,
  restrictions, and validation expectations.
- Authored `agent/hooks/hooks.md` and three PowerShell validation scripts
  (`verify-backend.ps1`, `verify-frontend.ps1`, `verify-repository.ps1`) as
  the documented hook equivalent, each returning a non-zero exit code on
  failure.
- Created this file and `evidence/skills-usage.md`.
- No backend/frontend application code was created; no dependencies were
  installed; no database was initialized.

**Files created:**
`AGENTS.md`, `CLAUDE.md`,
`agent/commands/specify.md`, `agent/commands/design.md`,
`agent/commands/plan-task.md`, `agent/commands/implement-task.md`,
`agent/commands/review.md`, `agent/commands/verify.md`,
`agent/skills/fastapi-module-builder.md`,
`agent/skills/rbac-security-reviewer.md`,
`agent/skills/grounded-retrieval-builder.md`,
`agent/skills/acceptance-test-generator.md`,
`agent/hooks/hooks.md`, `agent/hooks/verify-backend.ps1`,
`agent/hooks/verify-frontend.ps1`, `agent/hooks/verify-repository.ps1`,
`evidence/development-log.md`, `evidence/skills-usage.md`

---

## Phase 3 Correction — Factory Reference Removed

**Date:** 2026-12-02
**Status:** Completed.

- The human director clarified that this project uses **Claude Sonnet in
  VS Code only** — Factory was never configured or used.
- Deleted `agent/droids/factory-droids-example.md` (and the now-empty
  `agent/droids/` folder) in full; it is no longer part of this project.
- Removed Factory-specific wording from `AGENTS.md` and `CLAUDE.md`,
  replacing it with a generic statement that no specialized multi-agent
  platform/tooling was used, while keeping the general (non-claiming)
  acknowledgment that such platforms exist elsewhere.
- No application code was created and no task planning occurred during
  this correction.

**Files deleted:** `agent/droids/factory-droids-example.md`
**Files changed:** `AGENTS.md`, `CLAUDE.md`, `evidence/development-log.md`

---

## Phase 4 — Task Planning

**Date:** 2026-12-02
**Status:** Completed — awaiting human approval before Phase 5.

- Authored all ten implementation task files, each following the same
  17-section template (Task ID/Title, Objective, Requirement IDs,
  Acceptance-Criteria IDs, Design-Document References, Dependencies,
  Inputs, Expected Outputs, Files Expected to be Created/Changed,
  Detailed Implementation Steps, Required Tests, Validation Commands,
  Required Skills, Out-of-Scope Items, Risks and Mitigations, Definition of
  Done, Human-Approval Checkpoint).
- Explicitly sequenced the transactional version-snapshot work: TASK-005
  (Articles) implements direct field updates only; TASK-006 (Version
  History) wraps `update_article()` in the snapshot-then-mutate
  transaction, completing FR-017/FR-018/NFR-003. This split is documented
  in both task files and in `specs/006-requirement-traceability.md`.
- Cross-checked every planned `TEST-###` name and `TASK-###` assignment in
  each new task file against `specs/006-requirement-traceability.md`;
  found the matrix (already updated in Phase 2) to be fully consistent —
  no renumbering was required. Updated the matrix's introductory note to
  reflect that task files now exist, and added an explanatory note on the
  FR-017/018 TASK-005/TASK-006 split.
- No backend/frontend application code was created; no dependencies were
  installed; no database was initialized; no skills, hooks, or validation
  scripts were executed against real code, consistent with the Phase 4
  restriction.

**Files created:**
`tasks/TASK-001-foundation.md`, `tasks/TASK-002-database.md`,
`tasks/TASK-003-authentication.md`, `tasks/TASK-004-categories.md`,
`tasks/TASK-005-articles.md`, `tasks/TASK-006-version-history.md`,
`tasks/TASK-007-ai-retrieval.md`, `tasks/TASK-008-frontend.md`,
`tasks/TASK-009-integration-quality.md`,
`tasks/TASK-010-documentation-presentation.md`

**Files changed:** `specs/006-requirement-traceability.md`,
`evidence/development-log.md`

**Pending:** Human approval of Phase 4 before proceeding to Phase 5
(Implementation).

---

## Phase 5 — Foundation (TASK-001)

**Date:** 2026-12-02
**Status:** Completed and validated. Awaiting human approval before TASK-002.

- Implemented the backend skeleton per `tasks/TASK-001-foundation.md`:
  FastAPI app instance (`app/main.py`) with CORS restricted to a
  configured origin (SEC-005), a domain exception hierarchy
  (`app/core/exceptions.py`) mapped to safe HTTP responses (SEC-006),
  Pydantic Settings (`app/core/config.py`, SEC-004 — no secrets
  committed, `.env.example` only), console logging setup
  (`app/core/logging_config.py`, NFR-007), and a SQLAlchemy engine/session
  (`app/database/session.py`) backing a `GET /health` endpoint that
  reports real database connectivity (NFR-001, TEST-046).
- Created `backend/requirements.txt`, `backend/pyproject.toml` (Ruff
  config), `backend/.env.example`, `backend/run.py`, root `.gitignore`,
  root `README.md` stub, and an isolated-temp-DB pytest fixture
  (`app/tests/conftest.py`, SEC-009) with `app/tests/test_health.py`.
- Created a Python virtual environment at `backend/.venv` and installed
  all pinned dependencies from `requirements.txt`.
- **Incident:** while polling the first dependency-install attempt, a
  diagnostic terminal command inadvertently cancelled it mid-download
  (`ERROR: Operation cancelled by user`); `pip list` confirmed only `pip`
  itself was installed at that point. The install was re-run from scratch
  and completed successfully — no dependency was silently skipped.
- **Config fix:** `backend/pyproject.toml` originally set
  `[tool.ruff] exclude = ["data"]`, which replaces (not extends) Ruff's
  default exclude list — this caused `ruff format --check` to scan
  `.venv`'s third-party packages. Changed to `extend-exclude = ["data"]`.
- **Formatting fix:** `ruff format` reformatted one file (`app/main.py` —
  wrapped a long import and a long `return` statement) after the config
  fix above; `ruff format --check` then passed cleanly.
- Ran, with real executed output (not assumed): `pip check` (no broken
  requirements), `pip list` (all 12 direct dependencies present),
  `ruff format --check` (pass, 12 files), `ruff check` (all checks
  passed), `pytest app/tests -q` (2 passed), a live `uvicorn` run with
  manual `GET /` (200, `{"service":"KnowFlow AI","status":"ok"}`),
  `GET /health` (200, `{"status":"ok","database":"connected",
  "version":"0.1.0"}`), and `GET /docs` (200, Swagger UI HTML) —
  confirmed via the server's own access log, then the server was stopped.
  Also ran `agent/hooks/verify-backend.ps1` (PASS on all three checks,
  with the venv activated) and `agent/hooks/verify-repository.ps1`
  (PASS — `.gitignore` covers all required patterns; tracked-file scan
  skipped because git is not yet initialized in this repository).
- **Known limitation:** `app/main.py` uses the deprecated FastAPI
  `@app.on_event("startup")` API (produces a `DeprecationWarning` under
  the currently pinned fastapi 0.165.0); left as-is since it is
  non-blocking and out of TASK-001's scope — a candidate for a future
  lifespan-handler migration.
- **Known gap:** `specs/006-requirement-traceability.md` assigns SEC-005
  (CORS) to TASK-001 via `TEST-048`, but `tasks/TASK-001-foundation.md`
  itself never defines `TEST-048` — no automated CORS test exists yet.
  CORS is configured in code (non-wildcard origin) but is unverified by
  an automated test. Flagged in the traceability matrix for follow-up.
- Updated `specs/006-requirement-traceability.md` rows NFR-001 and SEC-004
  to "Passed" with the real evidence above; SEC-005 and NFR-004 left as
  "Not Started" since their listed validation artifacts (an automated
  CORS test, and `evidence/review-report.md`) do not exist yet.
- TASK-002 was **not** started.

**Files created:** `.gitignore`, `README.md`, `backend/requirements.txt`,
`backend/pyproject.toml`, `backend/.env.example`, `backend/run.py`,
`backend/app/__init__.py`, `backend/app/core/__init__.py`,
`backend/app/core/config.py`, `backend/app/core/logging_config.py`,
`backend/app/core/exceptions.py`, `backend/app/database/__init__.py`,
`backend/app/database/session.py`, `backend/app/main.py`,
`backend/app/tests/__init__.py`, `backend/app/tests/conftest.py`,
`backend/app/tests/test_health.py`, `backend/data/.gitkeep`,
`frontend/.gitkeep`

**Files changed:** `backend/pyproject.toml` (exclude → extend-exclude),
`backend/app/main.py` (ruff formatting), `specs/006-requirement-traceability.md`,
`evidence/development-log.md`, `evidence/skills-usage.md`

**Pending:** Human approval of TASK-001 before proceeding to TASK-002.

---

## Phase 5 — Database (TASK-002)

**Date:** 2026-12-02
**Status:** Completed and validated. Awaiting human approval before TASK-003.

- Implemented the full SQLAlchemy 2.x typed-mapping data layer per
  `tasks/TASK-002-database.md`: `User`, `Category`, `Tag` (+ `article_tags`
  association table with a composite primary key), `Article`, and
  `ArticleVersion` models (`app/models/`), a shared `Base` declarative
  class (`app/database/base.py`), a `create_all()`-based `init_db()`
  (`app/database/init_db.py`), and an idempotent seed script
  (`app/database/seed.py`) producing 3 demo users, 5 categories, and 5
  articles with a required DRAFT/PUBLISHED/ARCHIVED status mix.
- `Article` explicitly declares `foreign_keys=[...]` on all four
  user-role relationships (`creator`, `updater`, `publisher`, `archiver`)
  to avoid ambiguous-join errors from having four FKs to `users`.
  `ArticleVersion` enforces `UniqueConstraint("article_id",
  "version_number")`. Forward-referenced relationship type names
  (`Mapped["Article"]`, etc.) are resolved via `TYPE_CHECKING`-guarded
  imports to keep Ruff's `F821` check passing without introducing
  circular imports at runtime.
- Added `app/core/tags.py` (`normalize_tag_name`/`normalize_tag_names`,
  lowercase + dedupe) and a reusable `enable_sqlite_foreign_keys(engine)`
  function in `app/database/session.py` (refactored from an inline event
  listener) so SQLite FK enforcement (`PRAGMA foreign_keys=ON`) is applied
  consistently to both the real engine and test engines.
- Extended `app/tests/conftest.py` with a `db_session` fixture (isolated
  in-memory SQLite + `StaticPool`, `create_all()`, FK pragma applied) and
  added `app/tests/test_database.py` with 6 new tests: unique-email
  rejection, unique-category-name rejection, `article_tags` composite-key
  duplicate rejection, `ArticleVersion` unique-constraint rejection,
  ambiguous-join-free relationship resolution, and seed-idempotency
  (running `seed(session=...)` twice against an isolated DB and asserting
  unchanged row counts).
- **Database decision:** `init_db()`/`seed()` remain standalone,
  CLI-invoked scripts (`python -m app.database.init_db`,
  `python -m app.database.seed`), not wired into the FastAPI `lifespan`/
  `on_event("startup")` handler. Database initialization in this design is
  a distinct, explicitly-triggered deliverable (per the task's own
  "Database initialization" step), not implicit app-startup behavior, so
  the deprecated `@app.on_event("startup")` in `app/main.py` does **not**
  naturally belong to this task and remains deferred to TASK-009, per the
  human director's own conditional instruction.
- Ran, with real executed output (not assumed):
  - `ruff format --check` — initially found 2 files needing reformatting
    (`app/tests/conftest.py`, `app/tests/test_database.py`); fixed via
    `ruff format .`; re-check passed (24 files formatted).
  - `ruff check` — initially found 19 errors: 18 `F821` (undefined forward
    references `Article`/`User`/`Category`/`Tag`/`ArticleVersion` used as
    string type-hints inside `Mapped[...]`) and 1 unsorted import block.
    Fixed by adding `TYPE_CHECKING`-guarded imports in each affected model
    file and letting `ruff check --fix` sort the import block; added
    targeted `# noqa: UP042` on the two `str`+`enum.Enum` mixin classes
    (`UserRole`, `ArticleStatus`) since the `str` mixin is intentionally
    required for DB/JSON serialization and the suggested `enum.StrEnum`
    fix is flagged by Ruff itself as unsafe/behavior-changing. Re-check:
    all checks passed.
  - `pytest app/tests -q` — first run: 2 failures. `test_unique_email_rejected`
    and `test_unique_category_name_rejected` raised `IntegrityError` at
    `db.flush()` inside the duplicate-row helper call (SQLite enforces
    UNIQUE immediately, not deferred to `commit()`), outside the
    `pytest.raises` block. Fixed by moving the duplicate-insert call
    itself inside the `with pytest.raises(IntegrityError):` block.
    Re-run: **8 passed** (2 TASK-001 health tests + 6 new TASK-002 tests).
  - Also fixed an incidental `DeprecationWarning` found in the pytest
    output: `datetime.utcnow()` in `seed.py` replaced with
    `datetime.now(datetime.UTC)` (Ruff `UP017`); re-ran format/check/tests
    — still clean, 8 passed, no new warnings besides the pre-existing
    `on_event` deprecation.
  - `python -m app.database.init_db` — "Database initialized." (fresh
    `backend/data/knowflow.db`, prior stale file removed first).
  - `python -m app.database.seed` — run **twice** in sequence against the
    real local database — both runs printed "Seed complete." with no
    errors.
  - Direct `sqlite3` inspection of `backend/data/knowflow.db` after both
    seed runs: tables = `tags`, `categories`, `users`, `articles`,
    `article_tags`, `article_versions` (6, as expected — no
    `alembic_version`, consistent with the no-Alembic assumption);
    `users` = 3, `categories` = 5, `articles` = 5, `tags` = 14,
    `article_tags` = 14, `article_versions` = 0 (no edits have been made
    yet, so no version snapshots exist — expected at this stage);
    article status distribution = `ARCHIVED: 1, DRAFT: 1, PUBLISHED: 3`,
    matching the required mix exactly. `users.password_hash` values
    confirmed to be bcrypt hashes (`$2b$12$...`), not plaintext, for all
    3 demo accounts.
  - **Seed-idempotency confirmed two ways:** (a) the `test_seed_is_idempotent`
    pytest test (isolated in-memory DB, `seed()` called twice, asserts
    unchanged counts) passed; (b) the real local database's row counts
    were identical whether inspected after the 1st or 2nd `python -m
    app.database.seed` invocation (3 users / 5 categories / 5 articles in
    both cases) — no duplicates were created by the second run.
  - `agent/hooks/verify-backend.ps1` (venv activated) — **PASS** on all
    three checks (`ruff format --check`, `ruff check`, `pytest`, 8 passed).
  - `agent/hooks/verify-repository.ps1` — **PASS** (`.gitignore` covers
    `*.db`, `*.db-journal`, `backend/data/*.db`; tracked-file scan still
    skipped because git is not yet initialized).
- **Generated local database file:** `backend/data/knowflow.db` was left
  in place after inspection (confirmed covered by the existing `.gitignore`
  `*.db` / `backend/data/*.db` patterns, so it will not be committed); kept
  rather than deleted so it remains available for manual inspection and
  subsequent task development.
- Updated `specs/006-requirement-traceability.md`: `SEC-009` row →
  "Passed (TASK-002: `db_session` fixture creates isolated in-memory
  SQLite engine per test; verified via 6 passing tests in
  `test_database.py`)"; `NFR-005` row → "Partial — TASK-001 and TASK-002
  portions passed (8/8 tests via `verify-backend.ps1`); remaining tasks
  not started". No other rows were changed, since all remaining
  requirement IDs in the matrix map to business-logic tasks (TASK-003
  onward) not yet implemented.
- Updated `evidence/skills-usage.md` to log `fastapi-module-builder` usage
  for the TASK-002 data-layer portion.

**Files created:** `backend/app/models/__init__.py`,
`backend/app/models/enums.py`, `backend/app/models/user.py`,
`backend/app/models/category.py`, `backend/app/models/tag.py`,
`backend/app/models/article.py`, `backend/app/models/article_version.py`,
`backend/app/database/base.py`, `backend/app/database/init_db.py`,
`backend/app/database/seed.py`, `backend/app/core/tags.py`,
`backend/app/tests/test_database.py`

**Files changed:** `backend/app/database/session.py` (added
`enable_sqlite_foreign_keys()`), `backend/app/tests/conftest.py` (added
`db_session` fixture; `client` fixture now also creates tables and
enables FK pragma), `specs/006-requirement-traceability.md`,
`evidence/development-log.md`, `evidence/skills-usage.md`

**Pending:** Human approval of TASK-002 before proceeding to TASK-003.

---

## Phase 7 — Authentication (TASK-003)

**Date:** 2026-12-02
**Status:** Completed and validated. Awaiting human approval before TASK-004.

- Human director approved TASK-002 with two carried-forward follow-up
  items: (1) replace the deprecated FastAPI startup event with a lifespan
  handler during TASK-009 unless an earlier task naturally requires it —
  TASK-003 does not naturally require it (auth adds routes/dependencies,
  not startup behavior), so this remains deferred to TASK-009; (2) add the
  missing automated CORS test mapped to SEC-005/TEST-048 — **closed in
  this phase** (see below).
- Implemented password hashing/verification and JWT issuance/validation
  (`core/security.py` — reuses the same Passlib `CryptContext(schemes=
  ["bcrypt"])` format already used by `database/seed.py`, so TASK-002's
  seeded hashes verify correctly without re-seeding), a central role
  reference (`core/permissions.py`), a new `AuthenticationError` domain
  exception (`core/exceptions.py`, mapped to HTTP 401 in `main.py`),
  `schemas/auth.py` / `schemas/user.py` (response schema never includes
  `password_hash`), `repositories/user_repository.py` (`get_by_email`,
  `get_by_id` — queries only), `services/auth_service.py`
  (`authenticate()` — a single generic `AuthenticationError` for unknown
  email, wrong password, or inactive user, to prevent enumeration; logs
  only `email`/`user_id` + outcome, never the password or hash),
  `api/dependencies.py` (`get_current_user` — decodes the bearer token,
  loads and re-validates the user from the database on every request,
  rejects inactive users; `require_role(*roles)` factory raising
  `ForbiddenError` → 403), and `api/routes/auth.py`
  (`POST /auth/login`, `GET /auth/me`), registered under `/api/v1` in
  `main.py`.
- **Security decision:** JWT payload carries `sub` (user id) and `role`
  claims plus `iat`/`exp`; expiry is read from
  `ACCESS_TOKEN_EXPIRE_MINUTES` (env-configurable, SEC-002). `get_current_user`
  re-queries the database on every protected request (not just decoding
  the token's embedded role) so a user deactivated after token issuance is
  rejected immediately, per the task's explicit rule.
- **Security decision:** Added `app/tests/test_cors.py` (not in TASK-003's
  original file list, but required by this phase's instructions) to close
  the SEC-005/TEST-048 gap carried forward from TASK-001/TASK-002 — two
  tests asserting the configured frontend origin is allowed and an
  arbitrary unconfigured origin is not, using real `OPTIONS` preflight
  requests against `CORSMiddleware`.
- Ran, with real executed output (not assumed):
  - `ruff format --check` — found 3 unformatted files (`core/security.py`,
    `tests/test_auth.py`, `tests/test_permissions.py`); fixed via
    `ruff format .`; re-check passed (40 files).
  - `ruff check` — all checks passed, no errors.
  - `pytest app/tests -q` — first run: 2 failures in
    `test_permissions.py` (`test_protected_route_without_token_returns_401`,
    `test_require_role_rejects_disallowed_role_403`) — the throwaway
    test-local FastAPI app had no exception handlers for
    `AuthenticationError`/`ForbiddenError`, so those raised as unhandled
    500s instead of mapping to 401/403. Fixed by registering the same two
    handlers on the test-local app. Re-run: **21 passed** (8 existing +
    13 new: 8 in `test_auth.py`, 3 in `test_permissions.py`, 2 in
    `test_cors.py`).
  - `agent/hooks/verify-backend.ps1` (venv activated) — **PASS** on all
    three checks (21 passed).
  - `agent/hooks/verify-repository.ps1` — **PASS** (same as prior phases;
    tracked-file scan still skipped, git not yet initialized).
  - Started `uvicorn` on port 8010 and issued real HTTP requests: valid
    login (`POST /api/v1/auth/login` with seeded `admin@knowflow.local` /
    `AdminPass123!`) → 200, JSON body contained `access_token`,
    `token_type: "bearer"`, and `user` with **no `password_hash` field**;
    invalid-password login → 401; `GET /api/v1/auth/me` with the valid
    token → 200 with the correct user identity (no `password_hash`);
    `GET /api/v1/auth/me` with no `Authorization` header → 401; `OPTIONS
    /health` preflight with the configured origin (`http://localhost:5173`)
    → 200 with a matching `Access-Control-Allow-Origin` header; the same
    preflight with an arbitrary unconfigured origin → 400 Bad Request with
    no `Access-Control-Allow-Origin` header (confirmed via the server's own
    access log before the server was stopped).
  - Manually reviewed the live `uvicorn` console output for the entire
    session above: only `login_succeeded user_id=...` / `login_failed
    email=...` lines appear — no password, password hash, or JWT value was
    ever printed (SEC-008, NFR-007).
  - Applied the `rbac-security-reviewer` skill: enumerated the only two
    protected surfaces that exist at this point in the project
    (`GET /auth/me` via `get_current_user`; the throwaway `/admin-only`
    test route via `require_role`) and confirmed both are backend
    `Depends(...)`-enforced, never frontend-only; confirmed `require_role`
    returns 403 (not 401) for an authenticated-but-disallowed role and 401
    for no/invalid/expired token; confirmed no endpoint anywhere in the
    codebase returns `password_hash`. All other rows of the permission
    matrix (category/article/version/agent actions) are out of scope for
    this task since those endpoints do not exist yet — this is a scope
    boundary, not a finding. No Critical/High findings.
- **Known limitation (unchanged):** `app/main.py` still uses
  `@app.on_event("startup")`; TASK-003 did not naturally require a
  lifespan handler, so this remains deferred to TASK-009 per the human
  director's own conditional instruction.
- **Known/minor item (new):** the default dev `JWT_SECRET_KEY` value
  (`changeme-local-dev-secret`, 25 bytes) triggers a PyJWT
  `InsecureKeyLengthWarning` (recommends ≥32 bytes for HS256). This is the
  same placeholder-default pattern already flagged in TASK-003's own risk
  table (`.env.example` ships an obviously-fake value) and only affects a
  local/demo deployment using the unmodified default — not fixed as part
  of this task since it is a configuration concern, not a code defect.
- Updated `specs/006-requirement-traceability.md`: `FR-001`/`FR-002`/
  `FR-003`/`SEC-001`/`SEC-002` and `FR-004`/`FR-005` rows → "Passed";
  `FR-006`/`FR-007`/`FR-008`/`SEC-003` row → "Passed" (via the throwaway
  test route, as the task itself specifies); `SEC-005` row → "Passed"
  (closing the TASK-001/TASK-002 carried-forward gap); `NFR-002` and
  `NFR-007` rows → "Partial" (TASK-003 portion passed, later task portions
  not started); `NFR-005` row updated to include the TASK-003 test count
  (21/21) and incidentally fixed a `TASK-002..TASK-09` typo to
  `TASK-002..TASK-009`.
- Updated `evidence/skills-usage.md` to log `fastapi-module-builder` and
  `rbac-security-reviewer` usage for TASK-003.

**Files created:** `backend/app/core/security.py`,
`backend/app/core/permissions.py`, `backend/app/api/__init__.py`,
`backend/app/api/dependencies.py`, `backend/app/api/routes/__init__.py`,
`backend/app/api/routes/auth.py`, `backend/app/schemas/__init__.py`,
`backend/app/schemas/auth.py`, `backend/app/schemas/user.py`,
`backend/app/repositories/__init__.py`,
`backend/app/repositories/user_repository.py`,
`backend/app/services/__init__.py`, `backend/app/services/auth_service.py`,
`backend/app/tests/test_auth.py`, `backend/app/tests/test_permissions.py`,
`backend/app/tests/test_cors.py`

**Files changed:** `backend/app/core/exceptions.py` (added
`AuthenticationError`), `backend/app/main.py` (registered the auth router
and an `AuthenticationError` → 401 handler), `backend/app/tests/conftest.py`
(the `client` fixture now exposes `session_factory` so tests can seed
users directly into the same test database the app uses),
`specs/006-requirement-traceability.md`, `evidence/development-log.md`,
`evidence/skills-usage.md`

**Pending:** Human approval of TASK-003 before proceeding to TASK-004.

---

## Phase 8 — Categories (TASK-004)

**Date:** 2026-12-02
**Status:** Completed and validated. Awaiting human approval before TASK-005.

- Human director approved TASK-003 with two carried-forward known items:
  (1) replace the deprecated FastAPI startup event with a lifespan handler
  during TASK-009 — unchanged, still deferred; (2) use a strong 32+-byte
  random `JWT_SECRET_KEY` in the local `.env` used for the final
  demonstration, never committed — noted for the human director to action
  locally since `.env` is gitignored and not managed by the agent.
- Implemented the first full vertical slice (schema → repository →
  service → routes → tests) for category management:
  `schemas/category.py` (`CategoryCreate`/`CategoryUpdate` trim-and-reject-
  empty-name validators; `CategoryResponse`), `repositories/
  category_repository.py` (`list_active`, `get_by_id`, `get_active_by_id`,
  `get_by_name_case_insensitive`, `create`, `save` — queries only),
  `services/category_service.py` (`list_active_categories`,
  `get_active_category`, `assert_category_assignable` — the reusable
  inactive/missing-category guard TASK-005 will call,
  `create_category`/`update_category`/`deactivate_category` — all
  ADMIN-only business rules), and `api/routes/categories.py` wiring the
  five endpoints from `design/api-design.md` §3 with `Depends(require_role(
  UserRole.ADMIN))` on create/update/deactivate and `Depends(get_current_user)`
  on list/get. Registered under `/api/v1` in `main.py`.
- **Business decision:** duplicate-name checking is case-insensitive and
  enforced in the **service layer** (`get_by_name_case_insensitive` via
  SQL `lower(name) = lower(:name)`), not relied upon as a DB-level
  constraint — SQLite's default `UNIQUE` constraint on `categories.name`
  is case-sensitive, so `"Setup"` and `"setup"` would both pass the raw
  DB constraint; the service-layer check is what actually enforces FR-014's
  case-insensitive requirement.
- **Business decision:** `PATCH /categories/{id}` uses
  `payload.model_dump(exclude_unset=True)` so only explicitly-provided
  fields are applied, distinguishing "field omitted" from "field
  explicitly set to null" for `description`.
- **Business decision:** `DELETE /categories/{id}` returns **200 with the
  updated category body** (not 204), per `design/api-design.md` §3's
  explicit documented contract, which takes precedence over this phase's
  general instruction to prefer 204 "unless the approved API design
  specifies 200" — the approved design does specify 200.
- **Security decision:** both "category not found" and "category
  exists but is inactive" map to the same HTTP 404 on `GET`/`PATCH`, so a
  caller cannot distinguish a never-existing ID from a deactivated one.
- Added a global `RequestValidationError` → HTTP 400 handler in `main.py`
  (previously only domain `AppError` subclasses had handlers) so Pydantic
  schema validation failures (e.g., the empty-name check) return 400 per
  `design/api-design.md`'s documented "400 invalid input" contract,
  instead of FastAPI's framework default of 422.
- Ran, with real executed output (not assumed):
  - `ruff format --check` — found 2 unformatted files
    (`repositories/category_repository.py`, `tests/test_categories.py`);
    fixed via `ruff format .`; re-check passed (45 files).
  - `ruff check` — found 1 unsorted-import error in `test_categories.py`;
    fixed via `ruff check --fix`; re-check passed, all clean.
  - `pytest app/tests -q` — **39 passed** (21 existing + 18 new category
    tests), no failures this run.
  - `agent/hooks/verify-backend.ps1` (venv activated) — **PASS** on all
    three checks (39 passed).
  - `agent/hooks/verify-repository.ps1` — **PASS** (same as prior phases).
  - Re-initialized and re-seeded the local database
    (`python -m app.database.init_db` then `python -m app.database.seed`)
    for manual verification, then started `uvicorn` on port 8011 and
    issued real HTTP requests using the seeded demo accounts: ADMIN login
    → 200; `GET /api/v1/categories` → 200 (5 seeded active categories);
    `POST /api/v1/categories` (ADMIN, new category) → 201; duplicate-name
    `POST` (different case) → 409; EDITOR `PATCH` on the new category →
    403; ADMIN `PATCH` (description update) → 200; ADMIN `DELETE`
    (deactivation) → 200 with `is_active: false` in the response body;
    `GET /api/v1/categories` afterward → 200, confirmed the deactivated
    category was **absent** from the list (verified by checking its name
    was not present in the returned array) — all 8 required live-HTTP
    checks from this phase's instructions were executed and confirmed.
  - Direct `sqlite3` inspection of `backend/data/knowflow.db` after
    deactivation: `SELECT id, name, is_active FROM categories WHERE id=6`
    returned `(6, 'Live Verification Category', 0)` — the row still
    exists (not physically deleted) with `is_active=0`; total category
    count remained 6 (5 seeded + 1 created during this manual check),
    confirming no row was removed.
  - Applied the `rbac-security-reviewer` skill after implementation:
    enumerated all five category endpoints and confirmed each has the
    correct dependency per `design/security-design.md`'s permission
    matrix (`list`/`get` = any authenticated via `get_current_user`;
    `create`/`update`/`deactivate` = `require_role(UserRole.ADMIN)`,
    matching "Manage categories = ADMIN only" exactly); confirmed
    "missing" and "inactive" both resolve to the same 404 (no existence
    leak); confirmed no endpoint relies on frontend-only enforcement
    (verified directly against `api/routes/categories.py`, not
    documentation — no frontend exists yet in this project). **One Low
    finding:** the case-insensitive duplicate-name check is an
    application-level query, not an atomic DB-level constraint, so two
    concurrent create/rename requests with different-case names could in
    theory both pass the check before either commits (a race condition).
    Assessed as acceptable for this single-process local hackathon demo
    (not a Critical/High finding) and not fixed in this task; noted as a
    residual limitation.
- **Known limitation (unchanged):** `app/main.py` still uses
  `@app.on_event("startup")`, deferred to TASK-009.
- **Known/minor item (unchanged):** default dev `JWT_SECRET_KEY` still
  triggers `InsecureKeyLengthWarning` in tests; the human director's
  carried-forward item to use a strong 32+-byte secret in the local
  `.env` for the final demo applies here (not an agent-side code change,
  since `.env` is gitignored and never read or written by the agent).
- Updated `specs/006-requirement-traceability.md`: `FR-009`/`FR-010`/
  `FR-011` and `FR-012`/`FR-013`/`FR-014` rows → "Passed" with the real
  test/manual evidence above; `NFR-005` row updated to include the
  TASK-004 test count (39/39).
- Updated `evidence/skills-usage.md` to log `fastapi-module-builder` and
  `rbac-security-reviewer` usage for TASK-004, including the one Low
  finding from the RBAC review.

**Files created:** `backend/app/schemas/category.py`,
`backend/app/repositories/category_repository.py`,
`backend/app/services/category_service.py`,
`backend/app/api/routes/categories.py`,
`backend/app/tests/test_categories.py`

**Files changed:** `backend/app/main.py` (registered the categories
router; added a `RequestValidationError` → 400 handler),
`specs/006-requirement-traceability.md`, `evidence/development-log.md`,
`evidence/skills-usage.md`

**Pending:** Human approval of TASK-004 before proceeding to TASK-005.

---

## Phase 9 — Articles (TASK-005)

**Date:** 2026-12-02
**Status:** Completed and validated. Awaiting human approval before TASK-006.

- Human director approved TASK-004 with no new carried-forward items beyond
  the existing TASK-009 lifespan-handler deferral and the local-demo
  strong-`JWT_SECRET_KEY` reminder (both still open, unchanged).
- Implemented the full article module, explicitly **without** the
  transactional version-snapshot wrapping (deferred to TASK-006 per the
  approved phase order and the task's own scope note):
  `schemas/article.py` (`ArticleCreate`/`ArticleUpdate` with non-empty
  title/content validators; `ArticleListItem`/`ArticleDetail` built via
  explicit `from_model()` constructors rather than direct
  `model_validate(orm_obj)`, because the ORM's `creator` relationship and
  `Tag` objects don't match the response's `author`/`tags: list[str]`
  shapes; `ArticleDeleteResponse` matching `design/api-design.md`'s
  documented `{id, is_deleted: true}` delete-response contract),
  `repositories/article_repository.py` (`get_or_create_tags`, `create`,
  `save`, `get_by_id`, `list_articles` — role-`allowed_statuses`
  intersected with any caller `status` filter **before** the query runs,
  per FR-029; `SORTABLE_FIELDS` whitelist for `sort_by`),
  `services/article_service.py` (`create_article`, `list_articles`,
  `get_article`, `update_article`, `publish_article`, `archive_article`,
  `soft_delete_article`, plus `allowed_statuses_for()` reading the new
  `ARTICLE_VISIBLE_STATUSES` role map added to `core/permissions.py`), and
  `api/routes/articles.py` (all 7 endpoints from `design/api-design.md`
  §4, registered under `/api/v1` in `main.py`). Added
  `app/tests/test_articles.py` (27 tests) and extended
  `app/tests/test_permissions.py` with 5 article-specific 403 tests
  against the real app (not the throwaway test-local app used for
  TASK-003's dependency-isolation tests).
- **Lifecycle decision:** `update_article()` rejects editing an `ARCHIVED`
  article for **every** role, but with two different outward results by
  design: an EDITOR never sees an `ARCHIVED` article at all (their
  `allowed_statuses` excludes it), so `PATCH` returns **404** — the same
  ADR-002 existence-hiding behavior as a direct `GET`. An ADMIN *can* see
  it, so `PATCH` returns **409 Conflict** (`"Cannot edit an archived
  article."`) — visible-but-invalid-operation, not existence-hiding.
  Both outcomes are asserted by dedicated tests
  (`test_editor_cannot_edit_archived_article` → 404,
  `test_admin_cannot_edit_archived_article` → 409).
- **Lifecycle decision:** `publish_article()`/`archive_article()`/
  `soft_delete_article()` all fetch the article through the same
  role-`allowed_statuses`-filtered `get_by_id()` used by `GET`, so an
  EDITOR attempting to publish an article they cannot even see (e.g. an
  already-`ARCHIVED` one) gets 404, not 409 — consistent with ADR-002
  rather than leaking the article's true state to a role that shouldn't
  know it exists.
- **Visibility decision:** `article_repository.list_articles()` computes
  `effective_statuses = {status_filter} & allowed_statuses` (or the full
  `allowed_statuses` set if no filter was supplied) **before** building
  the query, so a VIEWER requesting `?status=DRAFT` gets an **empty**
  result set, never an error that would confirm draft content exists —
  verified by `test_status_filter_cannot_bypass_role_visibility`.
- **Security confirmation (not a new control, just verified during this
  task):** `sort_by` is validated against a literal 3-value whitelist
  (`SORTABLE_FIELDS`) in the service layer *before* the repository calls
  `getattr(Article, sort_by)`, so no caller-supplied string ever reaches
  `getattr` unchecked. The `search` filter uses SQLAlchemy's parameterized
  `.like()` (bound parameter), not raw string concatenation, so there is
  no SQL-injection surface from the `search`/`tag` query parameters.
- Ran, with real executed output (not assumed):
  - `ruff format --check` — found 2 unformatted files (long lines in
    `services/article_service.py` and `tests/test_articles.py`/
    `tests/test_permissions.py`); fixed via `ruff format .`; re-check
    passed (50 files).
  - `ruff check` — all checks passed after `--fix` on the above files, no
    remaining errors.
  - `pytest app/tests -q` — **71 passed** (39 existing + 32 new: 27 in
    `test_articles.py`, 5 in `test_permissions.py`) — **all passed on the
    first run**, no test-logic bugs found this phase.
  - `agent/hooks/verify-backend.ps1` (venv activated) — **PASS** on all
    three checks (71 passed).
  - `agent/hooks/verify-repository.ps1` — **PASS** (same as prior phases).
  - Re-initialized and re-seeded the local database, started `uvicorn` on
    port 8012, and ran the full required lifecycle script against real
    HTTP requests using the seeded demo accounts: ADMIN/EDITOR/VIEWER
    login → all 200; EDITOR creates a DRAFT article → 201 (status=DRAFT,
    tags normalized to `["networking", "setup"]` from
    `["  Setup  ", "setup", "Networking", ""]`-style input); VIEWER's
    article list did **not** contain the draft, and a direct
    `GET /articles/{id}` by VIEWER → 404; EDITOR publishes it → 200
    (`status=PUBLISHED`, `published_at` populated); VIEWER's list now
    **did** contain it, and direct `GET` → 200; `search=networking`,
    `tag=networking`, and `category_id=<id>` filters all returned the
    article; ADMIN archives it → 200 (`status=ARCHIVED`, `archived_at`
    populated); VIEWER's list no longer contained it, and VIEWER's direct
    `GET` → 404; EDITOR's direct `GET` → 404; ADMIN's direct `GET` → 200;
    ADMIN soft-deletes it → 200 with body `{"id":6,"is_deleted":true}`;
    it was absent from ADMIN's subsequent list (even with
    `?status=ARCHIVED`), and ADMIN's direct `GET` afterward → 404 — **all
    12 required live-HTTP lifecycle checks from this phase's instructions
    passed exactly as specified**, confirmed via the server's own access
    log before the server was stopped.
  - Direct `sqlite3` inspection of `backend/data/knowflow.db` after the
    full lifecycle: `SELECT id, title, status, is_deleted, published_by,
    published_at, archived_by, archived_at FROM articles WHERE id=6`
    returned `(6, 'Lifecycle Article', 'ARCHIVED', 1, 2,
    '2026-12-02 11:49:29.255424', 1, '2026-12-02 11:49:29.421517')` — the
    row still exists (not physically deleted) with `is_deleted=1`, and
    both `published_by`/`published_at` (editor, user id 2) and
    `archived_by`/`archived_at` (admin, user id 1) were correctly
    recorded; total article count remained 6 (5 seeded + 1 created),
    confirming no row was removed.
  - Applied the `rbac-security-reviewer` skill after implementation:
    enumerated all 7 article endpoints against
    `design/security-design.md`'s permission matrix and confirmed each
    carries the correct route-level dependency (`create`/`edit`/`publish`
    = `require_role(ADMIN, EDITOR)`; `archive`/`delete` =
    `require_role(ADMIN)` only; `list`/`get` = any authenticated via
    `get_current_user`, with role-based status visibility enforced inside
    the service/repository layer rather than at the route-decorator
    level, confirmed by reading `api/routes/articles.py` and
    `services/article_service.py` directly — not inferred from
    documentation). Confirmed the ADR-002 404-vs-403 rule is applied
    uniformly: a VIEWER or EDITOR reaching a restricted article through
    *any* code path (direct `GET`, `PATCH`, `publish`, `archive`) gets the
    same generic `"Article not found."` message, never a differentiated
    error that would confirm the article's existence or true state.
    Confirmed `FR-037`'s soft-delete exclusion is enforced by a single
    unconditional `is_deleted=false` filter applied identically for every
    role (not a role-conditional check that could be bypassed). **No
    Critical/High findings.** One **informational** note (not a finding):
    a few individual role/status `GET` combinations (e.g. EDITOR viewing
    a `PUBLISHED` article in isolation) aren't each asserted by their own
    dedicated unit test, but are exercised by the same shared
    `allowed_statuses_for()` code path covered by other passing tests
    (list-endpoint role-visibility tests) and were additionally confirmed
    during the live manual HTTP run.
- **Known limitations (unchanged):** `app/main.py` still uses
  `@app.on_event("startup")`, deferred to TASK-009; default dev
  `JWT_SECRET_KEY` still triggers `InsecureKeyLengthWarning` in tests
  (human-director action for the local demo `.env`, not an agent-side
  code change).
- **Deferred to TASK-006 (explicitly, not silently):** no `ArticleVersion`
  row is created on edit, and `Article.version_number` never increments —
  `update_article()` applies direct field mutations only. The
  `change_summary` field is accepted by `ArticleUpdate` and silently
  discarded (not persisted anywhere yet) — this is intentional per the
  task's scope note, not an oversight. FR-017/FR-018/NFR-003 in
  `specs/006-requirement-traceability.md` remain "Not Started" for this
  reason and were **not** marked Passed in this phase, even though
  TASK-005 implements the non-snapshotted half of article editing.
- Updated `specs/006-requirement-traceability.md`: `FR-015`/`FR-016`,
  `FR-019`..`FR-024`, `FR-025`..`FR-030`, `FR-031`/`FR-032`/`SEC-007`, and
  `FR-037` rows → "Passed" with the real test/manual evidence above;
  `NFR-005` row updated to include the TASK-005 test count (71/71).
  `FR-017`/`FR-018`/`NFR-003` deliberately left "Not Started" (see above).
- Updated `evidence/skills-usage.md` to log `fastapi-module-builder` and
  `rbac-security-reviewer` usage for TASK-005.

**Files created:** `backend/app/schemas/article.py`,
`backend/app/repositories/article_repository.py`,
`backend/app/services/article_service.py`,
`backend/app/api/routes/articles.py`, `backend/app/tests/test_articles.py`

**Files changed:** `backend/app/core/permissions.py` (added
`ARTICLE_VISIBLE_STATUSES`), `backend/app/main.py` (registered the
articles router), `backend/app/tests/test_permissions.py` (added 5
article-specific 403 tests against the real app),
`specs/006-requirement-traceability.md`, `evidence/development-log.md`,
`evidence/skills-usage.md`

**Pending:** Human approval of TASK-005 before proceeding to TASK-006.

---

## Phase 10 — Version History (TASK-006)

**Date:** 2026-12-03
**Status:** Completed and validated. Awaiting human approval before TASK-007.

- Human director approved TASK-005 with no new carried-forward items.
- Implemented transactional version snapshots: `schemas/version.py`
  (`ArticleVersionResponse`), `repositories/version_repository.py`
  (`create_snapshot`, `list_versions`, `get_version` — no commit; the
  caller owns the transaction), `services/version_service.py`
  (`snapshot_and_apply()` — single-transaction snapshot-then-mutate-then-
  increment-version_number helper with `db.rollback()` on any exception,
  including one raised inside the mutator after the snapshot insert;
  `list_versions`/`get_version` re-implement the small visibility/404
  check directly rather than importing `article_service`, to avoid a
  circular import since `article_service` now imports `version_service`),
  `api/routes/versions.py` (both endpoints, `require_role(ADMIN, EDITOR)`),
  registered in `main.py`. Refactored `services/article_service.py`:
  `update_article`/`publish_article`/`archive_article` now build a local
  `_apply()` mutator and call `version_service.snapshot_and_apply()`
  instead of mutating + `article_repository.save()` directly;
  `update_article()` now accepts and persists `change_summary` onto the
  snapshot (previously accepted-but-discarded in TASK-005).
  `soft_delete_article()` is unchanged (not wrapped — database-design.md
  §3 only documents edit/publish/archive as snapshot-worthy transitions).
- **Rollback verification:** the failure/rollback test
  (`test_failed_update_leaves_no_partial_version_ac023`) uses a real
  production code path rather than an artificial test double: a `PATCH`
  with an invalid `category_id` causes `assert_category_assignable()`
  (called from inside the mutator, after the snapshot has already been
  inserted into the session) to raise `ConflictError`. This proves
  `snapshot_and_apply()` rolls back the already-inserted snapshot
  together with the no-op mutation — verified directly against the
  database: zero `article_versions` rows and `version_number` unchanged
  at 1 after the 409 response.
- Ran, with real executed output: `ruff format` (1 file reformatted),
  `ruff check` (clean), `pytest app/tests -q` — **78 passed** (71 existing
  + 7 new in `test_versions.py`), confirming no regression in the
  TASK-005 article/publish/archive tests after the refactor.
  `agent/hooks/verify-backend.ps1` / `verify-repository.ps1` — both PASS.
- Updated `specs/006-requirement-traceability.md`: `FR-017`/`FR-018`/
  `NFR-003` and `FR-033`..`FR-036` rows → "Passed"; `NFR-005` test count
  → 78/78. Fixed a pre-existing typo in the `NFR-005` row's Task ID range.
- Updated `evidence/skills-usage.md` to log `fastapi-module-builder` usage
  for TASK-006 (no RBAC-reviewer re-run requested for this task; the
  route-level `require_role(ADMIN, EDITOR)` gating is identical to the
  pattern already reviewed for articles in TASK-005).

**Files created:** `backend/app/schemas/version.py`,
`backend/app/repositories/version_repository.py`,
`backend/app/services/version_service.py`,
`backend/app/api/routes/versions.py`, `backend/app/tests/test_versions.py`

**Files changed:** `backend/app/services/article_service.py` (wrapped
update/publish/archive in `snapshot_and_apply()`),
`backend/app/api/routes/articles.py` (pass `change_summary` through on
PATCH), `backend/app/main.py` (registered the versions router),
`specs/006-requirement-traceability.md`, `evidence/development-log.md`,
`evidence/skills-usage.md`

**Remaining limitations (unchanged):** `on_event` startup deprecation
still deferred to TASK-009; local `.env` strong-`JWT_SECRET_KEY` reminder
for the final demo still open (human-director action).

**Pending:** Human approval of TASK-006 before proceeding to TASK-007.

---

## Phase 11-13 — Frontend, Integration & Quality, Documentation (TASK-008, TASK-009, TASK-010)

**Date:** 2026-12-08
**Status:** Implemented and validated; awaiting human review of the pull request.

**Process note (honest record).** The repository already contained TASK-007
(Knowledge Agent: `agent_service`, `retrieval_service`, `test_agent.py`, 94
passing tests at the start of this session), but the log has no TASK-007
entry. No entry was invented here; it should be added by whoever approved that
task. TASK-008, TASK-009 and TASK-010 were done together in one session at the
project owner's request ("complete tasks 8-10 and raise a PR"), not one at a
time with a separate approval gate between them. The pull request is the
approval point for all three. This session ran in a Claude cloud workspace
working on a clone, not in VS Code; the PowerShell hook scripts could not be
executed there (no `pwsh`), so their underlying commands were run directly.

### TASK-008 — Frontend

- Replaced the Vite template with the full React app: routes `/login`,
  `/articles`, `/articles/:id`, `/articles/new`, `/articles/:id/edit`,
  `/articles/:id/versions`, `/categories`, `/ask-ai`; Axios client with bearer
  interceptor (ADR-004), auth provider, protected routes with cosmetic role
  gates, navbar, and all pages listed in the task.
- Additions beyond the task's file list (necessary adjacent): `api/endpoints.js`,
  `auth/authContext.js` and `auth/useAuth.js` (split so the react-refresh lint
  rule passes), `hooks/useApiData.js`, `components/Feedback.jsx`,
  `components/MarkdownLite.jsx` (safe renderer, no raw HTML), `components/AppLayout.jsx`,
  `pages/NotFoundPage.jsx`, `utils/format.js`, `frontend/.env.example`, a new favicon.
  Removed unused Vite scaffold files.
- Decision: article content and agent answers are rendered through React
  elements, never `dangerouslySetInnerHTML`.
- Defect found by the browser run and fixed: after logout the next sign-in was
  redirected to the previous user's page (`AuthContext`/`ProtectedRoute`).
- Results: `npm run lint` clean; `npm run build` succeeds; 19/19 steps of the
  scripted browser walkthrough pass against the real backend.

### TASK-009 — Integration and Quality

- Full backend run: **99 passed** (94 at the start, +5 added here). `ruff format
  --check` and `ruff check` clean. Frontend lint and build pass.
- Added tests for gaps: `test_journey.py` (AC-032), `test_error_handling.py`
  (SEC-006), `test_security_controls.py` (SEC-001, SEC-008).
- Fixed the deferred `on_event` deprecation by switching `main.py` to a FastAPI
  `lifespan` handler.
- Review: no Critical or High findings; three Medium and six Low items recorded
  in `evidence/review-report.md` (not fixed, out of scope for this task).
- Wrote `evidence/review-report.md`, `evidence/validation-report.md`,
  `evidence/requirement-results.md`; updated `specs/006-requirement-traceability.md`
  (73 requirements: 69 Passing, 2 Partial, 2 Not Applicable).
- Open items: NFR-007 partial, NFR-009 not human-timed, the strong
  `JWT_SECRET_KEY` for the final demo, and one run of the `.ps1` scripts on Windows.

### TASK-010 — Documentation and Presentation

- Replaced the README stub with the 26-section README; added `docs/architecture.md`,
  `docs/database-design.md`, `docs/api-overview.md`, `docs/demo-script.md`,
  `docs/presentation-outline.md` (Mermaid diagrams included); rewrote
  `frontend/README.md`.
- Verified: all internal links resolve; `init_db`, `seed`, `python run.py`, tests,
  lint and build were run as documented. Agentic-tooling statements follow
  `AGENTS.md` (no native hooks/skills/multi-agent platform claimed).

**Pending:** Human review and approval of the pull request. This is the final task.
