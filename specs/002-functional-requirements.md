# 002 — Functional Requirements

Status: Draft — pending human approval
Related: [001-project-intent.md](./001-project-intent.md)

Identifier format: `FR-###`. Each requirement is independently testable and
is referenced later from acceptance criteria, tasks, and tests.

## Authentication

- **FR-001** — The system shall allow a user to log in with `email` and
  `password` and receive a JWT `access_token`, `token_type`, and the
  authenticated `user` (`id`, `name`, `email`, `role`).
- **FR-002** — The system shall reject invalid credentials (unknown email or
  wrong password) with HTTP 401 and a generic error message that does not
  reveal which field was incorrect.
- **FR-003** — The system shall reject login attempts for an inactive user
  (`is_active = false`) with HTTP 401.

## Current-User Retrieval

- **FR-004** — The system shall provide an endpoint that returns the
  currently authenticated user's `id`, `name`, `email`, and `role` based on
  the bearer token.
- **FR-005** — The system shall reject the current-user request with
  HTTP 401 when the token is missing, invalid, or expired.

## Authorization

- **FR-006** — The backend shall enforce role-based access control (ADMIN,
  EDITOR, VIEWER) independently of any frontend restriction, for every
  protected endpoint.
- **FR-007** — The backend shall return HTTP 403 when an authenticated user
  attempts an action their role does not permit.
- **FR-008** — The backend shall return HTTP 401 when a protected endpoint
  is called without a valid bearer token.

## Category Management

- **FR-009** — ADMIN shall be able to create a category (`name`,
  `description`).
- **FR-010** — ADMIN shall be able to update a category's `name`,
  `description`, or `is_active` flag.
- **FR-011** — ADMIN shall be able to deactivate a category (logical
  deactivation; no physical deletion).
- **FR-012** — Any authenticated user shall be able to list active
  categories and retrieve a single category by ID.
- **FR-013** — The system shall prevent assignment of an inactive category
  to a newly created or updated article, while allowing existing articles to
  continue referencing an inactive category.
- **FR-014** — The system shall reject creation of a category with a
  duplicate `name` with HTTP 409.

## Article Creation

- **FR-015** — ADMIN and EDITOR shall be able to create an article with
  `title`, `content`, `category_id`, and optional `tags`; the article shall
  default to status `DRAFT`.
- **FR-016** — The system shall reject article creation referencing a
  missing or inactive category with an appropriate error.

## Article Editing

- **FR-017** — ADMIN and EDITOR shall be able to edit an existing article's
  `title`, `content`, `category_id`, and `tags`, with an optional
  `change_summary`.
- **FR-018** — Before applying an edit, the system shall persist the
  article's previous state as a version snapshot, and the update plus
  snapshot shall occur in a single transaction.

## Article Lifecycle

- **FR-019** — A newly created article shall default to status `DRAFT`.
- **FR-020** — ADMIN and EDITOR shall be able to publish a `DRAFT` article,
  transitioning it to `PUBLISHED`, recording `published_by` and
  `published_at`.
- **FR-021** — ADMIN shall be able to archive a `PUBLISHED` article,
  transitioning it to `ARCHIVED`, recording `archived_by` and `archived_at`.
- **FR-022** — ADMIN shall be able to soft-delete an article (`is_deleted =
  true`) without physically removing the row.
- **FR-023** — The system shall validate all status transitions in the
  service layer and reject invalid transitions (e.g., publishing an already
  `ARCHIVED` article, or archiving a `DRAFT` article) with an appropriate
  error.
- **FR-024** — EDITOR shall not be permitted to archive or soft-delete an
  article.

## Article Listing

- **FR-025** — The system shall provide a listing endpoint that returns
  non-deleted articles scoped to the caller's role: VIEWER sees only
  `PUBLISHED`; EDITOR sees `DRAFT` and `PUBLISHED`; ADMIN sees `DRAFT`,
  `PUBLISHED`, and `ARCHIVED`.
- **FR-026** — The listing response shall include enough data to render a
  list view: title, content preview, category, tags, status (where
  permitted), author, and last-updated date.

## Article Search

- **FR-027** — The listing endpoint shall support a `search` parameter that
  matches against article title and content, scoped to the same
  role-based visibility rules as FR-025.

## Article Filtering

- **FR-028** — The listing endpoint shall support filtering by
  `category_id`, `tag`, and `status`.
- **FR-029** — A `status` filter value that exceeds the caller's permitted
  visibility shall not expose restricted articles (e.g., a VIEWER
  requesting `status=DRAFT` must not receive draft content).

## Article Pagination

- **FR-030** — The listing endpoint shall support `page` and `page_size`
  parameters, with a maximum `page_size` of 100, and support `sort_by` /
  `sort_order`.

## Single Article Retrieval

- **FR-031** — The system shall provide a single-article endpoint that
  returns article detail (content, category, tags, author, version number)
  subject to the same role-based visibility as FR-025.
- **FR-032** — A VIEWER directly requesting a `DRAFT` or `ARCHIVED` article
  by ID shall receive HTTP 404 (see ADR-002, to be authored in design phase).

## Version History

- **FR-033** — ADMIN and EDITOR shall be able to list an article's version
  history in descending version order.
- **FR-034** — ADMIN and EDITOR shall be able to retrieve a specific
  version snapshot by `version_number`.
- **FR-035** — VIEWER shall not be able to access version-history endpoints.
- **FR-036** — Version restoration/rollback is out of scope for this
  delivery.

## Soft Deletion

- **FR-037** — Soft-deleted articles shall be excluded from listings,
  search results, single-article retrieval, and AI retrieval regardless of
  caller role.

## AI Questions

- **FR-038** — Any authenticated user (ADMIN, EDITOR, VIEWER) shall be able
  to submit a natural-language `question` to the Knowledge Agent via
  `POST /api/v1/agent/ask`.
- **FR-039** — The system shall reject an empty or whitespace-only question
  with an appropriate validation error.

## Grounded Answers

- **FR-040** — The Knowledge Agent shall build its answer only from content
  retrieved from `PUBLISHED`, non-deleted articles (see AI-001..AI-010 in
  non-functional/security specification).
- **FR-041** — When no retrieved passage meets the configured relevance
  threshold, the system shall return `grounded=false`, an empty `sources`
  list, and a fixed no-information message (not a fabricated answer).

## Source Attribution

- **FR-042** — Every grounded (`grounded=true`) response shall include at
  least one and at most three source entries, each with `article_id`,
  `title`, `excerpt`, `relevance_score`, and `url`.

## Retrieval Refresh

- **FR-043** — Publishing, editing, archiving, or soft-deleting an article
  shall refresh or invalidate the retrieval index so that subsequent
  Knowledge Agent queries reflect the current approved content set.

---
Next: [003-non-functional-requirements.md](./003-non-functional-requirements.md)
