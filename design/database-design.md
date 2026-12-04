# Database Design

Status: Draft — pending human approval
Related: [specs/002-functional-requirements.md](../specs/002-functional-requirements.md)
(FR-009..FR-037), [architecture.md](./architecture.md)

Engine: SQLite (file at `backend/data/knowflow.db`), accessed via
SQLAlchemy 2.x ORM. `Base.metadata.create_all()` is used for this hackathon
(Alembic intentionally omitted — see 005-assumptions-and-scope.md).

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ ARTICLES : "creates (created_by)"
    USERS ||--o{ ARTICLES : "updates (updated_by)"
    USERS ||--o{ ARTICLES : "publishes (published_by)"
    USERS ||--o{ ARTICLES : "archives (archived_by)"
    USERS ||--o{ ARTICLE_VERSIONS : "changes (changed_by)"
    CATEGORIES ||--o{ ARTICLES : "classifies"
    ARTICLES ||--o{ ARTICLE_VERSIONS : "has history"
    ARTICLES ||--o{ ARTICLE_TAGS : "tagged via"
    TAGS ||--o{ ARTICLE_TAGS : "applied via"

    USERS {
        int id PK
        string name
        string email UK
        string password_hash
        enum role
        bool is_active
        datetime created_at
        datetime updated_at
    }
    CATEGORIES {
        int id PK
        string name UK
        text description
        bool is_active
        datetime created_at
        datetime updated_at
    }
    ARTICLES {
        int id PK
        string title
        text content
        enum status
        int category_id FK
        int created_by FK
        int updated_by FK
        int published_by FK
        datetime published_at
        int archived_by FK
        datetime archived_at
        int version_number
        bool is_deleted
        datetime created_at
        datetime updated_at
    }
    TAGS {
        int id PK
        string name UK
    }
    ARTICLE_TAGS {
        int article_id PK_FK
        int tag_id PK_FK
    }
    ARTICLE_VERSIONS {
        int id PK
        int article_id FK
        int version_number
        string title_snapshot
        text content_snapshot
        enum status_snapshot
        int category_id_snapshot
        json tags_snapshot
        int changed_by FK
        string change_summary
        datetime created_at
    }
```

## 2. Table Definitions

### 2.1 `users` (FR-001..FR-008)

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| name | VARCHAR(255) | NOT NULL |
| email | VARCHAR(255) | NOT NULL, UNIQUE, indexed |
| password_hash | VARCHAR(255) | NOT NULL (SEC-001 — never plaintext) |
| role | ENUM(ADMIN, EDITOR, VIEWER) | NOT NULL |
| is_active | BOOLEAN | NOT NULL, default `true` |
| created_at | DATETIME | NOT NULL, default now |
| updated_at | DATETIME | NOT NULL, default now, on update now |

### 2.2 `categories` (FR-009..FR-014)

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| name | VARCHAR(150) | NOT NULL, UNIQUE |
| description | TEXT | nullable |
| is_active | BOOLEAN | NOT NULL, default `true` |
| created_at | DATETIME | NOT NULL |
| updated_at | DATETIME | NOT NULL |

Deletion behaviour: `DELETE /categories/{id}` performs **logical
deactivation** (`is_active = false`), never a physical row delete (FR-011).
Existing articles keep their `category_id` reference even if the category
later becomes inactive (FR-013); only *new/edited* assignments are blocked
from choosing an inactive category.

### 2.3 `articles` (FR-015..FR-037)

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| title | VARCHAR(250) | NOT NULL, indexed |
| content | TEXT | NOT NULL |
| status | ENUM(DRAFT, PUBLISHED, ARCHIVED) | NOT NULL, default DRAFT, indexed |
| category_id | INTEGER | FK → categories.id, NOT NULL, indexed |
| created_by | INTEGER | FK → users.id, NOT NULL |
| updated_by | INTEGER | FK → users.id, NOT NULL |
| published_by | INTEGER | FK → users.id, nullable |
| published_at | DATETIME | nullable |
| archived_by | INTEGER | FK → users.id, nullable |
| archived_at | DATETIME | nullable |
| version_number | INTEGER | NOT NULL, default 1 |
| is_deleted | BOOLEAN | NOT NULL, default `false` |
| created_at | DATETIME | NOT NULL, indexed (updated_at also indexed) |
| updated_at | DATETIME | NOT NULL, indexed |

Indexes: `title`, `status`, `category_id`, `updated_at` (per spec §10.3).
Relationships use explicit SQLAlchemy `foreign_keys=` and distinct
`relationship(..., foreign_keys=[...])` names (`creator`, `updater`,
`publisher`, `archiver`) to disambiguate the four FKs to `users` and avoid
circular-import / ambiguous-join errors (spec §11).

Deletion behaviour: soft delete only (`is_deleted = true`); never a physical
row delete, so version history and FK integrity remain intact (FR-022,
FR-037).

### 2.4 `tags` (normalization rules)

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| name | VARCHAR(100) | NOT NULL, UNIQUE |

Normalization (enforced in `article_service`/a tag-repository helper, not
the DB layer alone): trim surrounding whitespace, reject empty-after-trim
values, lower-case before storage/comparison, de-duplicate so the same
logical tag is never stored twice, and always display the normalized form.

### 2.5 `article_tags` (association)

| Column | Type | Constraints |
|---|---|---|
| article_id | INTEGER | FK → articles.id, part of composite PK |
| tag_id | INTEGER | FK → tags.id, part of composite PK |

Composite primary key `(article_id, tag_id)` — also serves as the required
uniqueness constraint preventing duplicate tag assignment.

### 2.6 `article_versions` (FR-018, FR-033..FR-036, NFR-003)

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| article_id | INTEGER | FK → articles.id, NOT NULL |
| version_number | INTEGER | NOT NULL |
| title_snapshot | VARCHAR(250) | NOT NULL |
| content_snapshot | TEXT | NOT NULL |
| status_snapshot | ENUM(DRAFT, PUBLISHED, ARCHIVED) | NOT NULL |
| category_id_snapshot | INTEGER | nullable (no FK constraint — historical reference only) |
| tags_snapshot | JSON/TEXT | serialized list of normalized tag names |
| changed_by | INTEGER | FK → users.id, NOT NULL |
| change_summary | VARCHAR(500) | nullable |
| created_at | DATETIME | NOT NULL |

Unique constraint: `(article_id, version_number)`.

## 3. Transaction Boundaries (FR-018, NFR-003, AC-022, AC-023)

The "edit article" operation is implemented as **one database transaction**
in `version_service`/`article_service`:

1. Read current `Article` row (row lock implicit via SQLAlchemy session).
2. Write an `ArticleVersion` row capturing the **pre-edit** state
   (`version_number` = current article version, snapshots of title,
   content, status, category, tags).
3. Apply the requested changes to the `Article` row.
4. Increment `Article.version_number`.
5. Commit. If any step raises, the whole transaction is rolled back —
   neither the version snapshot nor the article mutation is persisted
   (satisfies AC-023 / NFR-003).

Publish and archive operations are each a single transaction that updates
the status/actor/timestamp fields; they also create a version snapshot of
the pre-transition state so status history is reconstructible from
`article_versions`.

## 4. Query Patterns Supporting Visibility Rules

Repositories expose status-aware query builders, e.g.
`list_articles(viewer_role, filters, pagination)` which always applies
`is_deleted = false` and then layers a role-based status filter:

- VIEWER → `status = PUBLISHED`
- EDITOR → `status IN (DRAFT, PUBLISHED)`
- ADMIN → `status IN (DRAFT, PUBLISHED, ARCHIVED)`

This filter is applied **before** any caller-supplied `status` query
parameter is intersected with it, so a VIEWER cannot widen their own
visibility via query parameters (FR-029, AC-016).

## 5. Requirement Coverage

FR-009..FR-037, NFR-003, SEC-007, SEC-009 (test DB isolation uses the same
schema against a separate SQLite file/in-memory DB per test session).
