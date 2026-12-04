# TASK-002 — Database

## 1. Task ID and Title

TASK-002 — Database Models, Relationships, Initialization, and Seed Data

## 2. Objective

Implement the full SQLAlchemy schema (enums, models, relationships,
constraints, indexes), database initialization, an idempotent seed script
with demo users/categories/articles, and the isolated-test-database fixture
that every later task's tests will reuse.

## 3. Requirement IDs

Provides the persistence foundation required by FR-009..FR-037 (specific
business-rule enforcement is owned by the service-layer tasks that consume
this schema: TASK-004, TASK-005, TASK-006). Directly delivers SEC-009
(test-database isolation) and the schema-level half of NFR-003
(transaction-capable engine/session).

## 4. Acceptance-Criteria IDs

No AC-### is fully satisfied by schema alone; this task is a prerequisite
for AC-004 through AC-032. Schema-level correctness (constraints, composite
keys, idempotent seeding) is verified by this task's own tests below.

## 5. Design-Document References

- `design/database-design.md` (all sections — entities, constraints,
  indexes, transaction boundaries, query patterns).
- `design/architecture.md` §2 (models module must not import
  services/routes — avoids circular imports).

## 6. Dependencies

TASK-001 (foundation: `database/session.py`, `core/config.py`).

## 7. Inputs

`design/database-design.md`, master-brief §12 (seed data requirements:
3 demo users, 5 categories, 5 articles with specified statuses/content
length).

## 8. Expected Outputs

- `Base.metadata.create_all()` creates all six tables with correct
  constraints/indexes.
- Seed command populates demo data and is safe to run repeatedly.
- `conftest.py` provides an isolated SQLite test database fixture.

## 9. Files Expected to be Created or Changed

```
backend/app/models/__init__.py
backend/app/models/enums.py
backend/app/models/user.py
backend/app/models/category.py
backend/app/models/article.py
backend/app/models/tag.py
backend/app/models/article_version.py
backend/app/database/base.py
backend/app/database/init_db.py
backend/app/database/seed.py
backend/app/tests/conftest.py          (extended: isolated DB + session fixtures)
backend/app/tests/test_database.py     (new — schema/seed tests)
```

## 10. Detailed Implementation Steps

1. `models/enums.py`: `UserRole(ADMIN, EDITOR, VIEWER)`,
   `ArticleStatus(DRAFT, PUBLISHED, ARCHIVED)` as Python `enum.Enum`, mapped
   via SQLAlchemy `Enum`.
2. `models/user.py`: `User` model per `design/database-design.md` §2.1.
3. `models/category.py`: `Category` model per §2.2 (unique `name`,
   `is_active` default `true`).
4. `models/tag.py`: `Tag` model (unique `name`) and `article_tags`
   association table with composite PK `(article_id, tag_id)`.
5. `models/article.py`: `Article` model per §2.3 with **explicit**
   `foreign_keys=` and distinctly named relationships (`creator`,
   `updater`, `publisher`, `archiver`) for the four FKs to `users`, plus
   indexes on `title`, `status`, `category_id`, `updated_at`.
6. `models/article_version.py`: `ArticleVersion` model per §2.6 with unique
   constraint `(article_id, version_number)`.
7. `database/base.py`: declarative `Base`; import all models here so
   `create_all()` sees every table (avoids the classic "forgot to import a
   model" bug).
8. Enable `PRAGMA foreign_keys=ON` via a SQLAlchemy engine `connect` event
   listener (SQLite does not enforce FKs by default).
9. `database/init_db.py`: a callable that creates all tables against the
   configured `DATABASE_URL`.
10. `database/seed.py`: idempotent seed logic —
    - Upsert-by-unique-key for the 3 demo users (`admin@knowflow.local`,
      `editor@knowflow.local`, `viewer@knowflow.local`) with the documented
      passwords (hashed, never logged), skipping creation if the email
      already exists.
    - Upsert-by-name for the 5 categories (Application Setup,
      Troubleshooting, Production Support, Best Practices, FAQs).
    - Create-if-missing for the 5 seed articles (200–500 words each,
      realistic headings/steps) with the required status mix: ≥1 DRAFT,
      ≥3 PUBLISHED, ≥1 ARCHIVED; assign categories/tags; normalize tag
      names (trim, lowercase, dedupe) via a shared helper also used later
      by the article service.
    - Running the script twice must not create duplicate rows (verified by
      a test, not just assumed).
11. Extend `tests/conftest.py` with a fixture that creates a fresh SQLite
    database (temp file or `sqlite:///:memory:` with `StaticPool`), runs
    `create_all()`, overrides the `get_db` FastAPI dependency, and tears
    down after each test module — this fixture is what every later task's
    tests will import (SEC-009).

## 11. Required Tests

- `test_database.py::test_unique_email_rejected`
- `test_database.py::test_unique_category_name_rejected`
- `test_database.py::test_article_tags_composite_key_prevents_duplicates`
- `test_database.py::test_article_version_unique_constraint`
- `test_database.py::test_article_relationships_resolve_without_ambiguous_join`
  (queries `article.creator`, `.updater`, `.publisher`, `.archiver`)
- `test_database.py::test_seed_is_idempotent` (run seed twice, assert row
  counts unchanged on the second run)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_database.py -q
python -m pytest app/tests -q
```

## 13. Required Skills

- `agent/skills/fastapi-module-builder.md` — data-layer portion (models
  only; no routes/services are added in this task).

## 14. Out-of-Scope Items

- API routes, services, repositories beyond what's needed to seed data.
- Business-rule validation (inactive-category assignment guard, status
  transition rules) — owned by TASK-004/TASK-005.
- Authentication/password verification logic (TASK-003), though password
  **hashing at seed time** must use the same hashing function TASK-003 will
  verify against.

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Ambiguous FK joins between `articles` and `users` (4 FKs) | Explicit `foreign_keys=[...]` on every `relationship()`; covered by `test_article_relationships_resolve_without_ambiguous_join`. |
| SQLite not enforcing FK constraints by default | `PRAGMA foreign_keys=ON` connect-event listener, verified by the unique/constraint tests above actually raising. |
| Seed script run twice creates duplicate demo data | Upsert/create-if-missing logic keyed on unique fields, verified by `test_seed_is_idempotent`. |
| Seed password hashing diverges from TASK-003's verification function | Both import the same `core/security.py` function (written as part of TASK-003); if TASK-003 isn't done yet, seed.py defines a thin wrapper around the bcrypt hashing call that TASK-003 will formalize in `core/security.py` without changing the stored hash format. |

## 16. Definition of Done

- All 6 tables created with correct constraints/indexes.
- Seed script populates the required demo data and is proven idempotent by
  a passing test.
- Isolated test-database fixture exists in `conftest.py` and is used by
  this task's own tests (establishing the pattern for all later tasks).
- `ruff` and `pytest` validation commands pass.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-003 until the human director approves.
