# Independent Review Report

Read-only review per `agent/commands/review.md`, using the checklists in
`agent/skills/rbac-security-reviewer.md` and `agent/skills/grounded-retrieval-builder.md`.
**Date:** 2026-12-08 · **Scope:** whole backend plus the new frontend ·
**Result: no Critical or High findings.** Findings below are only what was
observed in code or runs; a checked area with no issue says so.

This was done by the same agent that wrote the frontend, so it is a structured
self-review, not an independent human or third-party review. A human review of
the Medium items is recommended before any real deployment.

## 1. RBAC permission matrix (checked against the route code)

Every route below was read in `backend/app/api/routes/`. "Tested" names the
pytest that proves the row.

| Endpoint | Guard in code | ADMIN | EDITOR | VIEWER | Tested |
|---|---|---|---|---|---|
| `POST /auth/login` | public | ok | ok | ok | `test_valid_login_ac001`, `..._ac002` |
| `GET /auth/me` | `CurrentUser` | ok | ok | ok | `test_current_user_*` |
| `GET /categories`, `GET /categories/{id}` | `CurrentUser` | ok | ok | ok | `test_authenticated_roles_can_list_active_categories` |
| `POST/PATCH/DELETE /categories…` | `require_role(ADMIN)` | ok | 403 | 403 | `test_editor_forbidden_from_creating_category_ac005`, `test_editor_and_viewer_cannot_update/deactivate_category` |
| `POST /articles` | `require_role(ADMIN, EDITOR)` | ok | ok | 403 | `test_viewer_cannot_create_article_real_endpoint` |
| `GET /articles`, `GET /articles/{id}` | `CurrentUser` + service visibility | all | DRAFT+PUBLISHED | PUBLISHED | `test_every_role_sees_only_permitted_statuses` |
| `PATCH /articles/{id}`, `POST …/publish` | `require_role(ADMIN, EDITOR)` | ok | ok | 403 | `test_viewer_cannot_edit/publish_article_real_endpoint` |
| `POST …/archive`, `DELETE /articles/{id}` | `require_role(ADMIN)` | ok | 403 | 403 | `test_editor_cannot_archive/delete_article_real_endpoint` |
| `GET …/versions[/{n}]` | `require_role(ADMIN, EDITOR)` | ok | ok | 403 | `test_viewer_forbidden_from_versions_ac010` |
| `POST /agent/ask` | `CurrentUser` | ok | ok | ok | `test_authentication_is_required`, `test_ask_valid_question` |
| `GET /health`, `GET /` | public | ok | ok | ok | `test_health_reports_ok` |

Object-level rules (ADR-002): VIEWER direct access to DRAFT/ARCHIVED returns
404, EDITOR direct access to ARCHIVED returns 404, ADMIN reaches ARCHIVED:
`test_viewer_404_on_direct_draft_access`, `test_viewer_and_editor_404_on_archived_admin_200`.
A caller-supplied `status` filter is intersected with the role's visible set:
`test_status_filter_cannot_bypass_role_visibility`. **No mismatch found.**
No endpoint relies on frontend checks: the UI's role gating is cosmetic, and
the walkthrough confirmed the backend decides (e.g. VIEWER gets 404 for a draft
whichever URL the UI is pointed at).

## 2. Grounded retrieval checklist

- Index source is `status == PUBLISHED and is_deleted is False` for every role
  (`retrieval_service.refresh_index`); DRAFT/ARCHIVED/soft-deleted cannot enter.
  Tests: `test_draft_article_never_retrieved_ac026`, `test_archived_article_never_retrieved_ac027`,
  `test_soft_deleted_article_never_retrieved`, `test_archiving_removes_article_from_later_retrieval_ac030`.
- No hardcoded answers: answers are assembled from retrieved excerpts
  (`agent_service.ask`); `test_no_hardcoded_answer_map`.
- Below-threshold questions return `grounded=false`, empty sources and the
  specified message: `test_irrelevant_question_grounded_false_ac028`.
- Read-only: `test_ask_does_not_modify_article_data`.
- Works with no LLM key: `test_works_without_llm_api_key_ac031`.
- **No issue found** in these areas, except M-1 below.

## 3. Findings

### Critical — none

### High — none

### Medium

**M-1. Retrieval index swap is not atomic (concurrency).**
`TfidfRetrievalService.index_published_articles` assigns `_vectorizer`,
`_matrix` and `_chunk_meta` one at a time on a process-wide singleton, and
every `/agent/ask` rebuilds it. Under concurrent requests a search could read a
new matrix with old chunk metadata (the `zip(..., strict=True)` would then
raise and return a generic 500). No wrong or restricted content can leak
(every rebuild uses the same PUBLISHED-only query), and the demo is
single-user, so this was not fixed. *Violates:* none directly (AI-001 intact);
robustness concern. *Suggested fix:* build the three values locally and publish
them as one tuple assignment, or guard with a lock.

**M-2. Default JWT secret is a weak, public value.**
`config.py` defaults `JWT_SECRET_KEY` to `changeme-local-dev-secret` (25 bytes)
when no `.env` exists, which is what produces PyJWT's
`InsecureKeyLengthWarning` in tests. `.env.example` documents replacing it and
`.env` is gitignored, but nothing stops the app starting in production with the
default. *Violates:* SEC-004 in spirit (documented, not enforced). *Suggested
fix:* fail startup, or log a warning, when the secret is the default.
This also matches the dev-log item "local `.env` strong secret reminder".

**M-3. Article lifecycle events are not logged.**
NFR-007 lists article lifecycle events and retrieval refresh among the events
to log. Observed logging is limited to startup, login success/failure, agent
query timing and unhandled errors. *Violates:* NFR-007 (partially).

### Low

- **L-1.** `init_db.py` / `seed.py` use `print` for completion messages
  (NFR-007 says not `print`). CLI scripts only.
- **L-2.** Failed-login log lines include the attempted email address. A user who
  types a password into the email box would write it to the log. No password
  field is ever logged (SEC-008 holds; `test_login_failure_log_never_contains_password_sec008`).
- **L-3.** The version-history API returns `changed_by` as a user id only, so
  the UI shows "User #3" instead of a name. Improving it needs an API contract
  change, which is out of scope for this task.
- **L-4.** The agent's answer is the concatenation of the top excerpts (no
  synthesis). This is by design (no paid LLM, ADR-003) but reads as raw
  article text; the frontend renders it as markdown so it is readable.
- **L-5.** Login has no rate limiting or lockout. Not required by the specs;
  listed as a future improvement in the README.
- **L-6.** Browser `localStorage` token storage (ADR-004) exposes the token to
  any script injected into the page. Accepted for the local demo; the
  frontend renders article content only through React elements (no
  `dangerouslySetInnerHTML`), which removes the usual injection route.

### Frontend defect found and fixed during this task

- **F-1 (fixed).** After an explicit logout the next sign-in on the same browser
  was redirected to the previous user's last page (visible in the browser run).
  Fixed in `AuthContext.jsx` / `ProtectedRoute.jsx`; the walkthrough passes
  after the fix.

## 4. Other areas checked with no issue found

Transaction boundaries (snapshot + mutation + version increment are one
transaction, with rollback proven by `test_failed_update_leaves_no_partial_version_ac023`);
status codes versus `design/api-design.md`; secret handling (no `.env` or `.db`
tracked; `.env.example` only); layering (route handlers contain no queries, DB
access sits in repositories); no unnecessary infrastructure; the frontend
never logs the token or Authorization header (the interceptor only sets it).
