# Requirement Results

Final status per requirement ID, from the TASK-009 run on 2026-12-08 (see
[`validation-report.md`](validation-report.md)). A requirement is **Passing** only if a test
or check named here was actually run and passed in that run.

**Totals:** 73 requirements: 69 Passing, 2 Partial, 2 Not Applicable, 0 Failing.

| Requirement | Status | Proof |
|---|---|---|
| FR-001 | Passing | test_valid_login_ac001 |
| FR-002 | Passing | test_invalid_password_returns_401_ac002, test_unknown_email_returns_same_generic_401 |
| FR-003 | Passing | test_inactive_user_login_rejected |
| FR-004 | Passing | test_current_user_with_valid_token_ac003 |
| FR-005 | Passing | test_current_user_missing_token_returns_401, test_current_user_invalid_token_returns_401, test_current_user_expired_token_returns_401 |
| FR-006 | Passing | test_require_role_allows_admin, test_viewer_cannot_create_article_real_endpoint, test_editor_cannot_archive_article_real_endpoint |
| FR-007 | Passing | test_require_role_rejects_disallowed_role_403, test_editor_forbidden_from_creating_category_ac005 |
| FR-008 | Passing | test_protected_route_without_token_returns_401 |
| FR-009 | Passing | test_admin_creates_category_ac004, test_editor_forbidden_from_creating_category_ac005 |
| FR-010 | Passing | test_admin_updates_category, test_editor_and_viewer_cannot_update_category |
| FR-011 | Passing | test_admin_deactivates_category, test_editor_and_viewer_cannot_deactivate_category |
| FR-012 | Passing | test_authenticated_roles_can_list_active_categories, test_deactivated_category_disappears_from_list |
| FR-013 | Passing | test_inactive_category_rejected_on_assignment, test_create_rejects_inactive_category |
| FR-014 | Passing | test_duplicate_category_name_returns_409, test_duplicate_name_on_update_returns_409 |
| FR-015 | Passing | test_admin_and_editor_can_create_draft_article, test_viewer_cannot_create_article |
| FR-016 | Passing | test_create_rejects_inactive_category |
| FR-017 | Passing | test_admin_and_editor_can_edit_permitted_articles, test_viewer_cannot_edit_article |
| FR-018 | Passing | test_edit_creates_version_snapshot_ac022, test_failed_update_leaves_no_partial_version_ac023 |
| FR-019 | Passing | test_admin_and_editor_can_create_draft_article (status DRAFT) |
| FR-020 | Passing | test_draft_can_be_published_and_records_publisher_and_timestamp, test_full_success_journey_ac032 |
| FR-021 | Passing | test_admin_can_archive_published_and_records_archiver_and_timestamp |
| FR-022 | Passing | test_admin_can_soft_delete_and_row_remains_in_database |
| FR-023 | Passing | test_invalid_publish_transition_is_rejected, test_editor_cannot_edit_archived_article |
| FR-024 | Passing | test_editor_and_viewer_cannot_archive_ac009, test_editor_cannot_delete_article_real_endpoint |
| FR-025 | Passing | test_every_role_sees_only_permitted_statuses |
| FR-026 | Passing | test_every_role_sees_only_permitted_statuses (list item fields); browser walkthrough list page |
| FR-027 | Passing | test_search_works_against_title_and_content |
| FR-028 | Passing | test_category_filtering_works, test_tag_filtering_works |
| FR-029 | Passing | test_status_filter_cannot_bypass_role_visibility |
| FR-030 | Passing | test_pagination_works, test_page_size_over_100_is_rejected |
| FR-031 | Passing | test_admin_sees_all_statuses, test_full_success_journey_ac032 |
| FR-032 | Passing | test_viewer_404_on_direct_draft_access, test_viewer_and_editor_404_on_archived_admin_200 |
| FR-033 | Passing | test_list_versions_descending_ac024 |
| FR-034 | Passing | test_get_specific_version_ac024 |
| FR-035 | Passing | test_viewer_forbidden_from_versions_ac010 |
| FR-036 | Not Applicable | Version restore is out of scope by the requirement itself |
| FR-037 | Passing | test_soft_deleted_articles_excluded_from_list, test_deleted_article_disappears_from_api_results, test_soft_deleted_article_never_retrieved |
| FR-038 | Passing | test_ask_valid_question, test_authentication_is_required |
| FR-039 | Passing | test_reject_empty_question |
| FR-040 | Passing | test_published_article_retrievable_ac025, test_no_hardcoded_answer_map |
| FR-041 | Passing | test_irrelevant_question_grounded_false_ac028 |
| FR-042 | Passing | test_grounded_answer_has_valid_1_to_3_sources_ac029, test_no_more_than_three_distinct_sources |
| FR-043 | Passing | test_archiving_removes_article_from_later_retrieval_ac030, test_soft_deleting_removes_article_from_later_retrieval |
| NFR-001 | Passing | Whole stack ran locally on SQLite with no external services (browser walkthrough 19/19); /health test_health_reports_ok |
| NFR-002 | Passing | Role claims in JWT plus server-side guards; permission matrix in review-report.md section 1 |
| NFR-003 | Passing | test_failed_update_leaves_no_partial_version_ac023 |
| NFR-004 | Passing | Code review of layering (review-report.md section 4): routes hold no queries; repositories hold no permission checks |
| NFR-005 | Passing | 99 backend tests passing in one run (validation-report.md) |
| NFR-006 | Passing | 21 agent calls: median 6 ms, max 9 ms on the seeded dataset (validation-report.md section 4); list and search ran instantly in the walkthrough |
| NFR-007 | Partial | Structured logging used for startup, auth events, agent timing and errors; article lifecycle events not logged and two CLI scripts use print (review-report.md M-3, L-1) |
| NFR-008 | Passing | README (26 sections) and five docs files exist; all internal links resolve; documented commands run (init_db, seed, run.py, tests, lint, build) |
| NFR-009 | Partial | The full journey runs end to end (test_full_success_journey_ac032 and 19-step browser run) and docs/demo-script.md is timed at about five minutes, but a person has not timed a live run |
| NFR-010 | Not Applicable | Delivery-scope constraint; not verifiable by a test. No out-of-scope infrastructure was added |
| NFR-011 | Passing | test_works_without_llm_api_key_ac031 |
| SEC-001 | Passing | test_passwords_are_stored_hashed_never_returned_sec001 |
| SEC-002 | Passing | test_current_user_expired_token_returns_401 |
| SEC-003 | Passing | test_permissions.py real-endpoint tests; review-report.md section 1 |
| SEC-004 | Passing | No .env or .db tracked by git; .env.example files only (weak default secret noted as M-2) |
| SEC-005 | Passing | test_cors_allows_configured_frontend_origin, test_cors_does_not_allow_unconfigured_origin |
| SEC-006 | Passing | test_unexpected_error_returns_safe_generic_response_sec006, test_validation_errors_use_standard_error_shape_sec006 |
| SEC-007 | Passing | test_viewer_404_on_direct_draft_access, test_viewer_and_editor_404_on_archived_admin_200, test_draft_article_never_retrieved_ac026, test_archived_article_never_retrieved_ac027 |
| SEC-008 | Passing | test_login_failure_log_never_contains_password_sec008; walkthrough backend log scanned for password/bearer/JWT: 0 hits |
| SEC-009 | Passing | conftest.py isolated database fixtures used by every test |
| AI-001 | Passing | test_published_article_retrievable_ac025 |
| AI-002 | Passing | test_draft_article_never_retrieved_ac026 |
| AI-003 | Passing | test_archived_article_never_retrieved_ac027 |
| AI-004 | Passing | test_grounded_answer_has_valid_1_to_3_sources_ac029 |
| AI-005 | Passing | test_irrelevant_question_grounded_false_ac028 |
| AI-006 | Passing | test_ask_does_not_modify_article_data |
| AI-007 | Passing | test_archiving_removes_article_from_later_retrieval_ac030, test_soft_deleting_removes_article_from_later_retrieval |
| AI-008 | Passing | test_works_without_llm_api_key_ac031 |
| AI-009 | Passing | test_no_hardcoded_answer_map |
| AI-010 | Passing | test_similarity_threshold_configurable_via_env |

## Acceptance criteria

| AC | Proof |
|---|---|
| AC-001 | test_valid_login_ac001; browser walkthrough step 1 |
| AC-002 | test_invalid_password_returns_401_ac002; browser walkthrough |
| AC-003 | test_current_user_with_valid_token_ac003 |
| AC-004, AC-005 | test_admin_creates_category_ac004, test_editor_forbidden_from_creating_category_ac005 |
| AC-006 | test_viewer_cannot_create_article_real_endpoint |
| AC-007, AC-008 | test_viewer_cannot_edit_article_real_endpoint, test_viewer_cannot_publish_article_real_endpoint |
| AC-009 | test_editor_and_viewer_cannot_archive_ac009 |
| AC-010 | test_viewer_forbidden_from_versions_ac010 |
| AC-011 | test_full_success_journey_ac032 (viewer search and open); browser walkthrough step 4 |
| AC-012, AC-013 | test_viewer_404_on_direct_draft_access, test_viewer_and_editor_404_on_archived_admin_200 |
| AC-014, AC-015, AC-016 | test_every_role_sees_only_permitted_statuses, test_status_filter_cannot_bypass_role_visibility |
| AC-017 | test_admin_and_editor_can_create_draft_article |
| AC-018 | test_draft_can_be_published_and_records_publisher_and_timestamp |
| AC-019 | test_admin_can_archive_published_and_records_archiver_and_timestamp |
| AC-020 | test_invalid_publish_transition_is_rejected, test_editor_cannot_edit_archived_article |
| AC-021 | test_admin_can_soft_delete_and_row_remains_in_database, test_deleted_article_disappears_from_api_results |
| AC-022, AC-023, AC-024 | test_edit_creates_version_snapshot_ac022, test_failed_update_leaves_no_partial_version_ac023, test_list_versions_descending_ac024 |
| AC-025 .. AC-031 | test_agent.py (`*_ac025` through `*_ac031`) |
| AC-032 | test_full_success_journey_ac032 (API) and the 19-step browser walkthrough (UI) |

Note: the AC to test mapping for AC-006 to AC-021 is by behaviour. Those tests carry `TEST-###` IDs in comments rather than `AC-###`, and were mapped here by reading them.

## Not Passing items to follow up

- NFR-007 (Partial): add article lifecycle logging (review M-3).
- NFR-009 (Partial): time one live run of the demo script.
- PowerShell hook scripts: run once on the Windows machine (not executable in the cloud workspace).
