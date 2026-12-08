# 006 — Requirement Traceability Matrix

Status: Updated through TASK-009 (2026-12-08)
Related: [002-functional-requirements.md](./002-functional-requirements.md),
[003-non-functional-requirements.md](./003-non-functional-requirements.md),
[004-acceptance-criteria.md](./004-acceptance-criteria.md)

This matrix maps each requirement to its design component, implementation
task, and test coverage. Design documents (architecture, database, API,
security, AI-retrieval, and ADRs) were authored in Phase 2 and are linked
below. As of Phase 4 (Task Planning), all ten task files
(`tasks/TASK-001-foundation.md` through `tasks/TASK-010-documentation-presentation.md`)
have been created and confirmed to match the Task IDs and Test ID names in
this matrix exactly — no reconciliation gaps were found. Test IDs below are the planned names; each Validation Status cell lists the
actual pytest function names (or checks) that were run, and TASK-009 recorded
the final results in `evidence/requirement-results.md`.

**Validation Status** values: `Passed` (a named test or check was run and passed),
`Partial` (some of the requirement is verified; the gap is stated), `Not Applicable`.
A status is only changed to `Passed` after an actual run.

## Authentication & Current User

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-001, FR-002, FR-003, SEC-001, SEC-002 | design/api-design.md, design/security-design.md | TASK-003 | TEST-001 (valid login), TEST-002 (invalid login), TEST-003 (inactive user login) | Passed (pytest: test_valid_login_ac001, test_invalid_password_returns_401_ac002, test_unknown_email_returns_same_generic_401, test_inactive_user_login_rejected; manual POST /api/v1/auth/login returned 200 with token for valid credentials and 401 for invalid) |
| FR-004, FR-005 | design/api-design.md | TASK-003 | TEST-004 (current user, valid token), TEST-005 (current user, missing/expired token) | Passed (pytest: test_current_user_with_valid_token_ac003, test_current_user_missing_token_returns_401, test_current_user_invalid_token_returns_401, test_current_user_expired_token_returns_401; manual GET /api/v1/auth/me returned 200 with token and 401 without) |

## Authorization

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-006, FR-007, FR-008, SEC-003 | design/security-design.md | TASK-003 | TEST-006 (protected endpoint, no token), TEST-007 (role-forbidden action → 403) | Passed (pytest: test_protected_route_without_token_returns_401, test_require_role_rejects_disallowed_role_403, test_require_role_allows_admin, using a throwaway test-local route per TASK-003 §10 step 9; `require_role` proven here only — no business endpoints exist yet to apply it to) |

## Category Management

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-009, FR-010, FR-011 | design/api-design.md, design/database-design.md | TASK-004 | TEST-008 (admin creates category), TEST-009 (editor forbidden), TEST-010 (admin deactivates category) | Passed (pytest: test_admin_creates_category_ac004, test_editor_forbidden_from_creating_category_ac005, test_viewer_forbidden_from_creating_category, test_admin_updates_category, test_editor_and_viewer_cannot_update_category, test_admin_deactivates_category, test_editor_and_viewer_cannot_deactivate_category; manual POST/PATCH/DELETE /api/v1/categories confirmed 201/200/403 as expected; direct SQLite inspection confirmed the deactivated row still exists with is_active=0) |
| FR-012, FR-013, FR-014 | design/api-design.md, design/database-design.md | TASK-004 | TEST-011 (list active categories), TEST-012 (inactive category rejected on article create), TEST-013 (duplicate category name → 409) | Passed (pytest: test_authenticated_roles_can_list_active_categories, test_list_categories_unauthenticated_returns_401, test_admin_retrieves_active_category, test_missing_category_returns_404, test_inactive_category_returns_404, test_deactivated_category_disappears_from_list, test_deactivated_category_detail_returns_404, test_inactive_category_rejected_on_assignment (via assert_category_assignable), test_duplicate_category_name_returns_409, test_duplicate_name_on_update_returns_409, test_empty_name_is_rejected; manual GET /api/v1/categories confirmed the deactivated category no longer appears in the list) |

## Article Creation & Editing

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-015, FR-016 | design/api-design.md, design/database-design.md | TASK-005 | TEST-014 (create article defaults to DRAFT), TEST-015 (reject inactive category) | Passed (pytest: test_admin_and_editor_can_create_draft_article, test_create_rejects_inactive_category, test_viewer_cannot_create_article, test_tags_are_normalized_and_deduplicated; manual POST /api/v1/articles confirmed 201 + status=DRAFT) |
| FR-017, FR-018, NFR-003 | design/database-design.md | TASK-006 | TEST-016 (edit creates version snapshot), TEST-017 (failed update leaves no partial version) | Passed (pytest: test_edit_creates_version_snapshot_ac022, test_failed_update_leaves_no_partial_version_ac023; `version_service.snapshot_and_apply()` wraps snapshot+mutation+version_number increment in one transaction with rollback on any exception, including a failure raised mid-mutator after the snapshot insert) |

> Note: TASK-006 completed the transactional snapshot wrapping deferred by
> TASK-005. FR-017/FR-018/NFR-003 are now fully satisfied.

## Article Lifecycle

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-019, FR-020, FR-021, FR-022, FR-023, FR-024 | design/api-design.md | TASK-005 | TEST-018 (publish records publisher/timestamp), TEST-019 (archive records archiver/timestamp), TEST-020 (invalid transition rejected), TEST-021 (editor cannot archive) | Passed (pytest: test_draft_can_be_published_and_records_publisher_and_timestamp, test_invalid_publish_transition_is_rejected, test_admin_can_archive_published_and_records_archiver_and_timestamp, test_editor_and_viewer_cannot_archive_ac009, test_admin_can_soft_delete_and_row_remains_in_database, plus real-endpoint 403 cases in test_permissions.py; manual publish/archive/delete HTTP calls confirmed published_by/published_at and archived_by/archived_at were recorded, verified directly in the database) |

## Article Listing, Search, Filtering, Pagination

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-025, FR-026, FR-027, FR-028, FR-029, FR-030 | design/api-design.md | TASK-005 | TEST-022 (role-scoped listing), TEST-023 (search by keyword), TEST-024 (filter by category/tag/status), TEST-025 (status filter cannot bypass role), TEST-026 (pagination bounds) | Passed (pytest: test_every_role_sees_only_permitted_statuses, test_status_filter_cannot_bypass_role_visibility, test_search_works_against_title_and_content, test_category_filtering_works, test_tag_filtering_works, test_pagination_works, test_page_size_over_100_is_rejected, test_safe_sort_fields_work, test_invalid_sort_field_is_rejected; manual GET /api/v1/articles with search/tag/category_id filters confirmed expected results) |

## Single Article Retrieval & Visibility

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-031, FR-032, SEC-007 | design/api-design.md, design/decisions/ADR-002-restricted-article-access.md | TASK-005 | TEST-027 (viewer views published), TEST-028 (viewer 404 on draft), TEST-029 (viewer 404 on archived), TEST-030 (admin sees all statuses) | Passed (pytest: test_viewer_404_on_direct_draft_access, test_viewer_and_editor_404_on_archived_admin_200, test_admin_sees_all_statuses; manual GET /api/v1/articles/{id} confirmed 404 for VIEWER/EDITOR on an ARCHIVED article and 200 for ADMIN on the same article, and 404 for VIEWER on a DRAFT article) |

## Version History

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-033, FR-034, FR-035, FR-036 | design/database-design.md, design/api-design.md | TASK-006 | TEST-031 (list versions descending), TEST-032 (retrieve specific version), TEST-033 (viewer forbidden from versions) | Passed (pytest: test_list_versions_descending_ac024, test_get_specific_version_ac024, test_viewer_forbidden_from_versions_ac010, test_publish_creates_version_snapshot, test_archive_creates_version_snapshot; GET /versions and /versions/{n} confirmed descending order and correct pre-edit snapshot content; VIEWER confirmed 403 on both endpoints) |

## Soft Deletion

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-037 | design/database-design.md | TASK-005 | TEST-034 (soft-deleted article excluded from listing/search/retrieval) | Passed (pytest: test_soft_deleted_articles_excluded_from_list, test_admin_can_soft_delete_and_row_remains_in_database, test_deleted_article_disappears_from_api_results; direct SQLite inspection confirmed the deleted row still exists with is_deleted=1 after DELETE) |

## AI Questions, Grounded Answers, Source Attribution, Retrieval Refresh

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| FR-038, FR-039 | design/ai-retrieval-design.md | TASK-007 | TEST-035 (ask valid question), TEST-036 (reject empty question) | Passed (pytest: test_ask_valid_question, test_reject_empty_question, test_authentication_is_required; TASK-009 re-run 99/99) |
| FR-040, AI-001, AI-002, AI-003, AI-006, AI-009 | design/ai-retrieval-design.md, design/decisions/ADR-003-local-retrieval.md | TASK-007 | TEST-037 (published retrievable), TEST-038 (draft never retrieved), TEST-039 (archived never retrieved), TEST-040 (no hardcoded answer map) | Passed (pytest: test_published_article_retrievable_ac025, test_draft_article_never_retrieved_ac026, test_archived_article_never_retrieved_ac027, test_soft_deleted_article_never_retrieved, test_no_hardcoded_answer_map, test_ask_does_not_modify_article_data) |
| FR-041, AI-005 | design/ai-retrieval-design.md | TASK-007 | TEST-041 (irrelevant question → grounded=false) | Passed (pytest: test_irrelevant_question_grounded_false_ac028; browser walkthrough confirmed the exact no-information message) |
| FR-042, AI-004 | design/ai-retrieval-design.md | TASK-007 | TEST-042 (grounded answer has 1-3 valid sources) | Passed (pytest: test_grounded_answer_has_valid_1_to_3_sources_ac029, test_no_more_than_three_distinct_sources; browser walkthrough showed source cards with article links) |
| FR-043, AI-007 | design/ai-retrieval-design.md | TASK-005, TASK-007 | TEST-043 (archiving removes article from later retrieval) | Passed (pytest: test_archiving_removes_article_from_later_retrieval_ac030, test_soft_deleting_removes_article_from_later_retrieval; browser walkthrough step 9) |
| AI-008, NFR-011 | design/ai-retrieval-design.md | TASK-007 | TEST-044 (works with no LLM API key configured) | Passed (pytest: test_works_without_llm_api_key_ac031) |
| AI-010 | design/ai-retrieval-design.md | TASK-007 | TEST-045 (threshold configurable via environment) | Passed (pytest: test_similarity_threshold_configurable_via_env) |

## Non-Functional Requirements

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| NFR-001 | design/architecture.md | TASK-001 | TEST-046 (health endpoint reports DB connectivity) | Passed (pytest 2/2; manual GET /health returned database="connected") |
| NFR-002 | design/security-design.md | TASK-003, TASK-009 | Covered by SEC-* tests above | Passed (JWT with role claims plus server-side guards on every route; permission matrix verified in evidence/review-report.md section 1) |
| NFR-004 | design/architecture.md, design/decisions/ADR-001-modular-monolith.md | TASK-001 | Manual code-structure review (evidence/review-report.md) | Passed (layering reviewed: no queries in route handlers, no permission checks in repositories; evidence/review-report.md section 4) |
| NFR-005 | design/architecture.md | TASK-002..TASK-009 | Full Pytest suite run via `agent/hooks/verify-backend.ps1` | Passed (TASK-009: 99 backend tests passing in a single run; frontend lint and build passing; evidence/validation-report.md) |
| NFR-006 | design/ai-retrieval-design.md | TASK-007 | TEST-047 (manual response-time spot check on seed dataset) | Passed (21 agent calls on the seeded dataset: median 6 ms, max 9 ms) |
| NFR-007 | design/security-design.md | TASK-003, TASK-005, TASK-007 | Manual log review (evidence/validation-report.md) | Partial (startup, auth, agent timing and error logging present and reviewed for secrets; article lifecycle events not logged and init_db/seed use print: evidence/review-report.md M-3, L-1) |
| NFR-008 | — | TASK-010 | README/docs completeness review | Passed (README with all 26 sections plus docs/*.md; internal links and documented commands verified in TASK-010) |
| NFR-009 | docs/demo-script.md | TASK-010 | Demo-flow walkthrough timing | Partial (full journey passes automated API test and a 19-step browser run, and docs/demo-script.md targets five minutes; a live human timing has not been done) |
| NFR-010 | — | all tasks | Delivery-scope review (project management check) | Not Applicable to automated testing (scope constraint; no out-of-scope infrastructure added) |
| NFR-011 | design/ai-retrieval-design.md | TASK-007 | TEST-044 (shared with AI-008) | Passed (pytest: test_works_without_llm_api_key_ac031) |

## Security Requirements (not already covered above)

| Requirement IDs | Design Component | Task ID | Test ID(s) | Validation Status |
|---|---|---|---|---|
| SEC-004 | design/security-design.md | TASK-001 | `agent/hooks/verify-repository.ps1` (.env not committed) | Passed (TASK-009: .gitignore covers required patterns; git ls-files shows no .env, *.db, venv, caches, node_modules or dist tracked. Default dev secret is weak if .env is skipped: evidence/review-report.md M-2) |
| SEC-005 | design/security-design.md | TASK-001 | TEST-048 (CORS restricted to configured origin) | Passed (TASK-003: automated `test_cors.py` — `test_cors_allows_configured_frontend_origin`, `test_cors_does_not_allow_unconfigured_origin`; manual OPTIONS /health preflight confirmed 200 + matching `Access-Control-Allow-Origin` header for the configured origin and 400 Bad Request with no CORS header for an unconfigured origin). Originally flagged as a TASK-001 gap since TASK-001's own spec never defined TEST-048; closed here per the carried-forward follow-up item from TASK-001/TASK-002 approval. |
| SEC-006 | design/security-design.md | TASK-009 | TEST-049 (unexpected error returns safe generic response) | Passed (pytest: test_unexpected_error_returns_safe_generic_response_sec006, test_validation_errors_use_standard_error_shape_sec006; added in TASK-009) |
| SEC-008 | design/security-design.md | TASK-009 | Manual log review for sensitive values | Passed (pytest: test_login_failure_log_never_contains_password_sec008; log scan of the walkthrough backend log found no password, bearer or JWT text; code review of every logger call) |
| SEC-009 | design/database-design.md | TASK-002 | Verified by `conftest.py` isolated test-DB fixture used across whole suite | Passed (TASK-002: `db_session` fixture creates isolated in-memory SQLite engine per test; verified via 6 passing tests in `test_database.py`) |

## Design Decisions Not Tied to a Single Requirement ID

| Design Decision | Design Component | Related Requirements/Assumptions | Task ID | Validation Status |
|---|---|---|---|---|
| Modular monolith (one deployable backend + SPA, no microservices) | design/decisions/ADR-001-modular-monolith.md | NFR-001, NFR-004, NFR-010 | TASK-001 | Passed (one backend process, one SQLite file, one SPA; reviewed in TASK-009) |
| Browser localStorage token (hackathon-only, production alternative documented) | design/decisions/ADR-004-browser-token-storage.md | 005-assumptions-and-scope.md (assumption 2), SEC-002 | TASK-008 | Passed (frontend stores the token in localStorage through api/client.js; used in the 19-step browser walkthrough; token never logged) |

---

This matrix will be revisited and updated (statuses changed, Test IDs
reconciled with actual file/test names) at the end of each implementation
phase, per `AGENTS.md` traceability-update requirement.

---
End of Phase 1 specification set.
