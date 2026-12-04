# TASK-005 — Articles

## 1. Task ID and Title

TASK-005 — Article Creation, Editing, Lifecycle, Listing, Search, Filtering,
Pagination, Soft Deletion, and Visibility Rules

## 2. Objective

Implement the full article module: create (DRAFT default), edit, publish,
archive, soft-delete, role-scoped listing with search/filter/pagination,
and single-article retrieval honoring the restricted-access 404 rule —
**without** the transactional version-snapshot wrapping, which is added by
TASK-006.

> **Scope note (approved sequencing):** per the approved phase order,
> "Transactional snapshots" and "Version increments" are TASK-006's
> responsibility. This task delivers a fully working, non-placeholder edit
> endpoint that updates the article directly; TASK-006 then wraps
> `article_service.update_article()` (and, per `design/database-design.md`
> §3, optionally the publish/archive transitions) with the required
> pre-change snapshot inside one transaction. FR-018/NFR-003 are therefore
> only **fully** satisfied once TASK-006 is complete — this is tracked
> explicitly in both tasks' Definition of Done, not silently assumed.

## 3. Requirement IDs

FR-015, FR-016, FR-017 (field update only — see scope note), FR-019,
FR-020, FR-021, FR-022, FR-023, FR-024, FR-025, FR-026, FR-027, FR-028,
FR-029, FR-030, FR-031, FR-032, FR-037, SEC-007.

## 4. Acceptance-Criteria IDs

AC-006, AC-007, AC-008, AC-009, AC-011, AC-012, AC-013, AC-014, AC-015,
AC-016, AC-017, AC-018, AC-019, AC-020, AC-021.

## 5. Design-Document References

- `design/api-design.md` §4 (articles endpoint table), §7 (restricted
  direct-access rule — 404, ADMIN exempt for ARCHIVED per approved
  correction).
- `design/database-design.md` §2.3, §4 (role-based query filtering).
- `design/decisions/ADR-002-restricted-article-access.md`.
- `design/security-design.md` §2.1 (permission matrix).

## 6. Dependencies

TASK-002 (articles/tags tables), TASK-003 (auth/RBAC), TASK-004 (category
assignability guard reused here).

## 7. Inputs

`assert_category_assignable()` from `services/category_service.py`
(TASK-004).

## 8. Expected Outputs

- ADMIN/EDITOR can create, edit, publish articles; only ADMIN can archive
  or soft-delete.
- VIEWER sees only PUBLISHED, non-deleted articles everywhere (list,
  search, filter, direct GET).
- A VIEWER or EDITOR requesting an ARCHIVED article directly by ID gets
  404; ADMIN gets 200 (approved correction to ADR-002).
- A VIEWER requesting a DRAFT article directly by ID gets 404.
- Invalid status transitions are rejected with 409.

## 9. Files Expected to be Created or Changed

```
backend/app/schemas/article.py
backend/app/models/__init__.py          (ensure tag/article_tags exported)
backend/app/repositories/article_repository.py
backend/app/services/article_service.py
backend/app/api/routes/articles.py
backend/app/main.py                     (register articles router)
backend/app/tests/test_articles.py
backend/app/tests/test_permissions.py   (extend: article-specific 403 cases)
```

## 10. Detailed Implementation Steps

1. `schemas/article.py`: `ArticleCreate`, `ArticleUpdate` (all fields
   optional + `change_summary`), `ArticleListItem`, `ArticleDetail`,
   `ArticleListResponse` (paginated) matching `design/api-design.md` §4.
2. `repositories/article_repository.py`: role-aware `list_articles(filters,
   pagination, allowed_statuses)` that applies `is_deleted=false` and
   intersects any caller `status` filter with `allowed_statuses` **before**
   querying (never widen visibility via query params — FR-029); `get_by_id`
   that also respects `allowed_statuses` (returns `None` → mapped to 404 by
   the service, satisfying ADR-002/FR-032, with ADMIN's `allowed_statuses`
   including ARCHIVED).
3. Tag normalization helper (reuse from TASK-002's seed logic, refactored
   into a shared `services/tag_utils.py` or similar if not already shared):
   trim, reject-empty, lowercase, dedupe.
4. `services/article_service.py`:
   - `create_article()` — ADMIN/EDITOR; defaults `status=DRAFT`; calls
     `assert_category_assignable()`.
   - `update_article()` — ADMIN/EDITOR; applies field changes directly
     (version-snapshot wrapping added by TASK-006); re-validates category
     if changed.
   - `publish_article()` — ADMIN/EDITOR; validates current status is
     `DRAFT`; validates category still active; sets `published_by`,
     `published_at`; raises `InvalidTransitionError` (409) otherwise;
     triggers `retrieval_service.refresh_index()` once TASK-007 exists
     (import guarded/no-op until then, or deferred — see Out-of-Scope).
   - `archive_article()` — ADMIN only; validates current status is
     `PUBLISHED`; sets `archived_by`, `archived_at`.
   - `soft_delete_article()` — ADMIN only; sets `is_deleted=true`.
   - Role-based `allowed_statuses()` helper: VIEWER={PUBLISHED};
     EDITOR={DRAFT,PUBLISHED}; ADMIN={DRAFT,PUBLISHED,ARCHIVED}.
5. `api/routes/articles.py`: wire all 7 endpoints from
   `design/api-design.md` §4 with correct `require_role` placement; map
   `article_service` domain exceptions to 400/403/404/409 per the API
   design's error table.
6. Add article-specific `test_permissions.py` cases: VIEWER→403 on
   create/edit/publish; EDITOR→403 on archive/delete.

## 11. Required Tests

- `test_articles.py::test_create_defaults_to_draft_ac017` (TEST-014)
- `test_articles.py::test_create_rejects_inactive_category` (TEST-015)
- `test_articles.py::test_publish_records_publisher_and_timestamp_ac018` (TEST-018)
- `test_articles.py::test_archive_records_archiver_and_timestamp_ac019` (TEST-019)
- `test_articles.py::test_invalid_transition_rejected_ac020` (TEST-020)
- `test_articles.py::test_editor_cannot_archive_ac009` (TEST-021)
- `test_articles.py::test_role_scoped_listing_ac014_ac015` (TEST-022)
- `test_articles.py::test_search_by_keyword` (TEST-023)
- `test_articles.py::test_filter_by_category_tag_status` (TEST-024)
- `test_articles.py::test_status_filter_cannot_bypass_role_ac016` (TEST-025)
- `test_articles.py::test_pagination_bounds_max_page_size_100` (TEST-026)
- `test_articles.py::test_viewer_views_published_ac011` (TEST-027)
- `test_articles.py::test_viewer_404_on_draft_ac012` (TEST-028)
- `test_articles.py::test_viewer_and_editor_404_on_archived_admin_200_ac013` (TEST-029)
- `test_articles.py::test_admin_sees_all_statuses_ac014` (TEST-030)
- `test_articles.py::test_soft_deleted_excluded_everywhere_ac021` (TEST-034)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_articles.py app/tests/test_permissions.py -q
.\..\agent\hooks\verify-backend.ps1
```

## 13. Required Skills

- `agent/skills/fastapi-module-builder.md` — primary.
- `agent/skills/rbac-security-reviewer.md` — verify the full permission
  matrix for articles, including the ADR-002 404 behavior for every
  role/status combination.
- `agent/skills/acceptance-test-generator.md` — for the 15 AC-referenced
  tests above.

## 14. Out-of-Scope Items

- Transactional version-snapshot creation on edit (TASK-006).
- Calling `retrieval_service.refresh_index()` with a real implementation
  (TASK-007) — this task wires the call site but TASK-007 provides the
  real `RetrievalService`; until then the call is to a stub that does
  nothing (not a business-logic placeholder — purely an integration seam
  documented here and completed in TASK-007).
- Frontend article list/detail/form UI (TASK-008).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| `status` query parameter lets a VIEWER see DRAFT articles | Repository intersects requested status with role's `allowed_statuses` before querying; covered by `test_status_filter_cannot_bypass_role_ac016`. |
| ADMIN archived-article exemption accidentally applied to EDITOR too | Explicit `allowed_statuses()` per role, with a dedicated test covering all three roles against an ARCHIVED article. |
| Retrieval-refresh stub call site forgotten when TASK-007 lands | Documented explicitly in this task and as a TASK-007 dependency/input. |

## 16. Definition of Done

- All required tests pass; every AC in §4 has a named, passing test.
- `rbac-security-reviewer` skill run with no unresolved Critical/High
  findings for articles.
- `ruff`/`pytest` validation commands pass.
- Explicitly documented (not silently left): FR-018/NFR-003 remain
  incomplete until TASK-006 adds the version-snapshot transaction.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-006 until the human director approves.
