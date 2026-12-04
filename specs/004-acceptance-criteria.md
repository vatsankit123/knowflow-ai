# 004 — Acceptance Criteria

Status: Draft — pending human approval
Related: [002-functional-requirements.md](./002-functional-requirements.md),
[003-non-functional-requirements.md](./003-non-functional-requirements.md)

Identifier format: `AC-###`, in Given/When/Then form. Each AC references the
requirement ID(s) it validates.

## Authentication & Current User

- **AC-001** (FR-001) — Given valid demo credentials, when the user submits
  `POST /auth/login`, then the response is HTTP 200 with `access_token`,
  `token_type`, and a `user` object containing `id`, `name`, `email`, `role`.
- **AC-002** (FR-002) — Given an incorrect password, when the user submits
  `POST /auth/login`, then the response is HTTP 401 with a generic error
  message.
- **AC-003** (FR-004, FR-005) — Given a valid bearer token, when the client
  calls `GET /auth/me`, then the response is HTTP 200 with the caller's
  `id`, `name`, `email`, `role`; given no token or an expired token, then
  the response is HTTP 401.

## Authorization / Permissions

- **AC-004** (FR-009, SEC-003) — Given an authenticated ADMIN, when they
  call `POST /categories`, then the category is created (HTTP 201).
- **AC-005** (FR-009, SEC-003) — Given an authenticated EDITOR, when they
  call `POST /categories`, then the response is HTTP 403.
- **AC-006** (FR-015, SEC-003) — Given an authenticated VIEWER, when they
  call `POST /articles`, then the response is HTTP 403.
- **AC-007** (FR-017) — Given an authenticated VIEWER, when they call
  `PATCH /articles/{id}`, then the response is HTTP 403.
- **AC-008** (FR-020) — Given an authenticated VIEWER, when they call
  `POST /articles/{id}/publish`, then the response is HTTP 403.
- **AC-009** (FR-021, FR-024) — Given an authenticated EDITOR, when they
  call `POST /articles/{id}/archive`, then the response is HTTP 403.
- **AC-010** (FR-035) — Given an authenticated VIEWER, when they call
  `GET /articles/{id}/versions`, then the response is HTTP 403.

## Article Visibility

- **AC-011** (FR-025, FR-032) — Given a PUBLISHED article, when a VIEWER
  requests it by ID, then the response is HTTP 200 with the article detail.
- **AC-012** (FR-032, SEC-007) — Given a DRAFT article, when a VIEWER
  requests it directly by ID, then the response is HTTP 404.
- **AC-013** (FR-032, SEC-007) — Given an ARCHIVED article, when a VIEWER
  requests it directly by ID, then the response is HTTP 404.
- **AC-014** (FR-025) — Given a mix of DRAFT, PUBLISHED, and ARCHIVED
  articles, when an ADMIN lists articles, then all three non-deleted
  statuses are present in the result.
- **AC-015** (FR-025) — Given a mix of DRAFT and PUBLISHED articles, when an
  EDITOR lists articles, then DRAFT and PUBLISHED are present and ARCHIVED
  is excluded (unless explicitly scoped otherwise by design).
- **AC-016** (FR-029) — Given a VIEWER, when they call
  `GET /articles?status=DRAFT`, then no DRAFT articles are returned.

## Article Lifecycle

- **AC-017** (FR-019) — Given valid input, when ADMIN or EDITOR creates an
  article, then its initial status is `DRAFT`.
- **AC-018** (FR-020) — Given a DRAFT article, when it is published, then
  its status becomes `PUBLISHED` and `published_by`/`published_at` are set.
- **AC-019** (FR-021) — Given a PUBLISHED article, when ADMIN archives it,
  then its status becomes `ARCHIVED` and `archived_by`/`archived_at` are
  set.
- **AC-020** (FR-023) — Given a DRAFT article, when ADMIN attempts to
  archive it directly, then the request is rejected with an appropriate
  error (invalid transition).
- **AC-021** (FR-022, FR-037) — Given an article, when ADMIN soft-deletes
  it, then it no longer appears in listings, search, single-article
  retrieval, or AI retrieval for any role.

## Version History

- **AC-022** (FR-018) — Given a PUBLISHED article, when it is edited, then
  a version snapshot of the prior state is stored and the article's
  `version_number` increments.
- **AC-023** (FR-018, NFR-003) — Given an edit request that fails partway,
  when the transaction is rolled back, then neither the article change nor
  a partial version snapshot is persisted.
- **AC-024** (FR-033, FR-034) — Given an article with multiple versions,
  when ADMIN or EDITOR lists its versions, then they are returned in
  descending version order and individual snapshots can be retrieved.

## Knowledge Agent / Grounded Retrieval

- **AC-025** (AI-001, FR-040) — Given a PUBLISHED article containing
  relevant content, when an authenticated user asks a related question via
  `POST /agent/ask`, then the response has `grounded=true` and includes at
  least one source referencing that article.
- **AC-026** (AI-002) — Given an article still in DRAFT status, when a user
  asks a question only that draft could answer, then the response does not
  reference the draft article and does not fabricate an answer from it.
- **AC-027** (AI-003, AI-007) — Given an article that has been archived,
  when a user asks a question that previously matched it while published,
  then the response no longer references the archived article.
- **AC-028** (AI-005, FR-041) — Given a question unrelated to any published
  content, when the user asks it, then the response has `grounded=false`,
  an empty `sources` list, and the fixed no-information message.
- **AC-029** (FR-042) — Given multiple relevant published articles, when a
  grounded answer is produced, then the `sources` list contains no more
  than three entries, each with `article_id`, `title`, `excerpt`,
  `relevance_score`, and `url`.
- **AC-030** (FR-043, AI-007) — Given a PUBLISHED article is archived or
  soft-deleted, when a subsequent question is asked that previously matched
  it, then the retrieval index no longer returns that article as a source.
- **AC-031** (AI-008) — Given no LLM API key is configured in the
  environment, when a question is asked, then the Knowledge Agent still
  returns a valid grounded or no-information response using local TF-IDF
  retrieval.

## End-to-End Success Journey

- **AC-032** (full journey) — Given an EDITOR creates a DRAFT article, a
  VIEWER cannot access it (AC-012); when the EDITOR publishes it, the
  VIEWER can then search for and open it (AC-011), ask a related question
  and receive a grounded answer with a source link (AC-025); when the
  EDITOR updates the article, the previous version is stored (AC-022); when
  an ADMIN archives it, the VIEWER and Knowledge Agent can no longer access
  it (AC-013, AC-027).

---
Next: [005-assumptions-and-scope.md](./005-assumptions-and-scope.md)
