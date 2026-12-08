# Database design (summary)

Condensed from [`design/database-design.md`](../design/database-design.md).
SQLite through SQLAlchemy 2; tables are created with `create_all()`.

```mermaid
erDiagram
    USERS ||--o{ ARTICLES : "created_by, updated_by, published_by, archived_by"
    USERS ||--o{ ARTICLE_VERSIONS : "changed_by"
    CATEGORIES ||--o{ ARTICLES : classifies
    ARTICLES ||--o{ ARTICLE_VERSIONS : "has history"
    ARTICLES ||--o{ ARTICLE_TAGS : "tagged via"
    TAGS ||--o{ ARTICLE_TAGS : "applied via"

    USERS {
        int id PK
        string email UK
        string password_hash
        enum role
        bool is_active
    }
    CATEGORIES {
        int id PK
        string name UK
        bool is_active
    }
    ARTICLES {
        int id PK
        string title
        text content
        enum status
        int category_id FK
        int version_number
        bool is_deleted
        datetime published_at
        datetime archived_at
    }
    TAGS {
        int id PK
        string name UK
    }
    ARTICLE_TAGS {
        int article_id PK
        int tag_id PK
    }
    ARTICLE_VERSIONS {
        int id PK
        int article_id FK
        int version_number
        string title_snapshot
        text content_snapshot
        enum status_snapshot
        json tags_snapshot
        int changed_by FK
        string change_summary
    }
```

## Tables

| Table | Purpose | Notes |
|---|---|---|
| `users` | Accounts and roles (ADMIN, EDITOR, VIEWER) | Passwords stored only as bcrypt hashes; inactive users cannot log in |
| `categories` | Article grouping | Deactivated, never deleted; unique name |
| `articles` | Wiki content | Status DRAFT / PUBLISHED / ARCHIVED; `is_deleted` for soft delete; actor and timestamp fields for publish and archive |
| `tags`, `article_tags` | Normalised tags (trimmed, lower-case, de-duplicated) | Composite primary key prevents duplicates |
| `article_versions` | Snapshot of the state **before** each edit, publish or archive | Unique on `(article_id, version_number)` |

## Rules worth knowing

- **Atomic history.** An edit writes the version snapshot, applies the change and
  increments `version_number` in one transaction; any failure rolls back both
  (FR-018, NFR-003, tested by `test_failed_update_leaves_no_partial_version_ac023`).
- **Role visibility.** Queries always exclude soft-deleted rows and then limit status
  by role: VIEWER sees PUBLISHED; EDITOR sees DRAFT and PUBLISHED; ADMIN sees all three.
  A caller's `status` filter is intersected with that set, never widened.
- **Tests use their own database** (in-memory or a temporary file), never the
  development database (SEC-009).
