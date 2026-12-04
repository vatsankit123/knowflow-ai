# TASK-006 — Version History

## 1. Task ID and Title

TASK-006 — Transactional Version Snapshots, Version Increments, and Version
History Endpoints

## 2. Objective

Wrap `article_service.update_article()` (and, per
`design/database-design.md` §3, the publish/archive transitions) in a
single transaction that snapshots the pre-change state into
`article_versions` before applying the mutation, increments
`Article.version_number`, and exposes read-only version-history endpoints
for ADMIN/EDITOR.

## 3. Requirement IDs

FR-017 (completing the "optional `change_summary`" part not finished in
TASK-005), FR-018, FR-033, FR-034, FR-035, FR-036, NFR-003.

## 4. Acceptance-Criteria IDs

AC-010, AC-022, AC-023, AC-024.

## 5. Design-Document References

- `design/database-design.md` §2.6 (article_versions table), §3
  (transaction boundaries — the authoritative step-by-step for this task).
- `design/api-design.md` §5 (version-history endpoints).

## 6. Dependencies

TASK-002 (article_versions table), TASK-005
(`article_service.update_article()`, `publish_article()`,
`archive_article()` must exist to be wrapped).

## 7. Inputs

The existing (unwrapped) service methods from TASK-005.

## 8. Expected Outputs

- Editing a PUBLISHED (or DRAFT) article stores a pre-edit snapshot and
  increments `version_number`; a failure during the operation leaves
  neither the snapshot nor the article mutation persisted.
- `GET /articles/{id}/versions` (ADMIN/EDITOR) returns versions in
  descending order; `GET /articles/{id}/versions/{version_number}` returns
  one snapshot; VIEWER gets 403 on both.

## 9. Files Expected to be Created or Changed

```
backend/app/schemas/version.py
backend/app/repositories/version_repository.py
backend/app/services/version_service.py
backend/app/services/article_service.py   (wrap update/publish/archive)
backend/app/api/routes/versions.py
backend/app/main.py                       (register versions router)
backend/app/tests/test_versions.py
```

## 10. Detailed Implementation Steps

1. `schemas/version.py`: `ArticleVersionResponse` matching
   `design/api-design.md` §5.
2. `repositories/version_repository.py`: `create_snapshot(article, actor,
   change_summary)` (serializes current title/content/status/category/tags
   into a new `ArticleVersion` row at the article's **current**
   `version_number`), `list_versions(article_id)` descending,
   `get_version(article_id, version_number)`.
3. `services/version_service.py`: `snapshot_and_apply(article, mutator_fn,
   actor, change_summary)` — a single-transaction helper: begin
   transaction → `create_snapshot()` → call `mutator_fn(article)` (applies
   the actual field changes) → increment `article.version_number` → commit;
   on any exception, roll back both the snapshot insert and the mutation.
4. Refactor `article_service.update_article()` to call
   `version_service.snapshot_and_apply()` instead of mutating directly;
   same for `publish_article()`/`archive_article()` per the database
   design's documented intent (pre-transition snapshot), keeping FR-020/
   FR-021's own required fields (`published_by/at`, `archived_by/at`)
   intact.
5. `api/routes/versions.py`: wire the two endpoints with
   `require_role("ADMIN", "EDITOR")`.
6. Add a deliberately-failing-midway test double (e.g., a mutator that
   raises after the snapshot step) to prove rollback behavior.

## 11. Required Tests

- `test_versions.py::test_edit_creates_version_snapshot_ac022` (TEST-016)
- `test_versions.py::test_failed_update_leaves_no_partial_version_ac023` (TEST-017)
- `test_versions.py::test_list_versions_descending_ac024` (TEST-031)
- `test_versions.py::test_get_specific_version_ac024` (TEST-032)
- `test_versions.py::test_viewer_forbidden_from_versions_ac010` (TEST-033)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_versions.py app/tests/test_articles.py -q
.\..\agent\hooks\verify-backend.ps1
```

## 13. Required Skills

- `agent/skills/fastapi-module-builder.md` — for the new versions
  schema/repository/service/route slice.
- `agent/skills/acceptance-test-generator.md` — for the 5 AC-referenced
  tests above, including the rollback-on-failure negative test.

## 14. Out-of-Scope Items

- Version restoration/rollback-to-previous-version (explicitly out of
  scope for this delivery per `specs/005-assumptions-and-scope.md`).
- Any diff/comparison UI (frontend, TASK-008, and even there only a
  "view snapshot," not a rich diff, per the master brief).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Snapshot and mutation committed as two separate transactions | Both steps happen inside one SQLAlchemy session/transaction in `snapshot_and_apply()`; proven by the rollback test (`test_failed_update_leaves_no_partial_version_ac023`). |
| `version_number` drifts out of sync with the count of stored snapshots | Snapshot is always written at the **pre-change** `version_number`, then the article's `version_number` is incremented — tested directly. |
| Wrapping publish/archive breaks their existing FR-020/021 field-setting behavior | Existing TASK-005 tests for publish/archive timestamps are re-run as part of this task's validation to catch regressions. |

## 16. Definition of Done

- All required tests pass, including the rollback-on-failure test.
- Existing TASK-005 article tests still pass after the refactor (no
  regression).
- FR-018/NFR-003 are now fully satisfied (previously deferred from
  TASK-005).

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-007 until the human director approves.
