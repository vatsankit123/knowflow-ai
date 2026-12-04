# API Design

Status: Draft — pending human approval
Related: [specs/002-functional-requirements.md](../specs/002-functional-requirements.md),
[database-design.md](./database-design.md),
[security-design.md](./security-design.md)

Base prefix: `/api/v1`. All responses are JSON. All list/detail endpoints
below (except `/health` and `/auth/login`) require a valid `Authorization:
Bearer <token>` header; see [security-design.md](./security-design.md) for
the authentication flow.

Standard error shape (SEC-006):

```json
{ "error": { "code": "FORBIDDEN", "message": "You do not have permission to perform this action." } }
```

## 1. Health

| Method | Path | Role | Notes |
|---|---|---|---|
| GET | `/health` | public | Returns `{status, database: "connected"|"unavailable", version}`. No DB path, no stack trace, no secrets (SEC-006). |

## 2. Authentication (FR-001..FR-005)

| Method | Path | Role | Request | Response | Status | Errors |
|---|---|---|---|---|---|---|
| POST | `/api/v1/auth/login` | public | `{email, password}` | `{access_token, token_type: "bearer", user: {id, name, email, role}}` | 200 | 401 invalid credentials / inactive user |
| GET | `/api/v1/auth/me` | any authenticated | — | `{id, name, email, role}` | 200 | 401 missing/invalid/expired token |

## 3. Categories (FR-009..FR-014)

| Method | Path | Role | Request | Response | Status | Errors |
|---|---|---|---|---|---|---|
| GET | `/api/v1/categories` | any authenticated | query: none required | list of active categories | 200 | 401 |
| POST | `/api/v1/categories` | ADMIN | `{name, description?}` | created category | 201 | 400 invalid input, 401, 403, 409 duplicate name |
| GET | `/api/v1/categories/{id}` | any authenticated | — | category | 200 | 401, 404 not found |
| PATCH | `/api/v1/categories/{id}` | ADMIN | `{name?, description?, is_active?}` | updated category | 200 | 400, 401, 403, 404, 409 |
| DELETE | `/api/v1/categories/{id}` | ADMIN | — | updated category (`is_active=false`) | 200 | 401, 403, 404 |

## 4. Articles (FR-015..FR-032, FR-037)

| Method | Path | Role | Request | Response | Status | Errors |
|---|---|---|---|---|---|---|
| POST | `/api/v1/articles` | ADMIN, EDITOR | `{title, content, category_id, tags?[]}` | created article (status=DRAFT) | 201 | 400, 401, 403, 404 (category), 409 (inactive category) |
| GET | `/api/v1/articles` | any authenticated | query: `page, page_size(<=100), search, category_id, tag, status, sort_by, sort_order` | `{items[], page, page_size, total}` | 200 | 400 invalid params, 401 |
| GET | `/api/v1/articles/{id}` | any authenticated | — | article detail incl. category, tags, author, version_number | 200 | 401, 404 (not found, soft-deleted, or restricted for caller's role — see §6) |
| PATCH | `/api/v1/articles/{id}` | ADMIN, EDITOR | `{title?, content?, category_id?, tags?[], change_summary?}` | updated article | 200 | 400, 401, 403, 404, 409 (inactive category / invalid state) |
| POST | `/api/v1/articles/{id}/publish` | ADMIN, EDITOR | — | article with status=PUBLISHED | 200 | 401, 403, 404, 409 invalid transition / inactive category |
| POST | `/api/v1/articles/{id}/archive` | ADMIN | — | article with status=ARCHIVED | 200 | 401, 403, 404, 409 invalid transition |
| DELETE | `/api/v1/articles/{id}` | ADMIN | — | `{id, is_deleted: true}` | 200 | 401, 403, 404 |

List-endpoint role scoping (FR-025, FR-029): the effective `status` filter
is **intersected** with the caller's role-visibility set
(VIEWER={PUBLISHED}; EDITOR={DRAFT,PUBLISHED}; ADMIN={DRAFT,PUBLISHED,ARCHIVED}),
so a disallowed `status` value yields an empty result set, never an error
that reveals restricted data exists.

## 5. Version History (FR-033..FR-036)

| Method | Path | Role | Request | Response | Status | Errors |
|---|---|---|---|---|---|---|
| GET | `/api/v1/articles/{id}/versions` | ADMIN, EDITOR | — | versions, descending by `version_number` | 200 | 401, 403 (VIEWER), 404 |
| GET | `/api/v1/articles/{id}/versions/{version_number}` | ADMIN, EDITOR | — | version snapshot | 200 | 401, 403, 404 |

## 6. Knowledge Agent (FR-038..FR-043, AI-001..AI-010)

| Method | Path | Role | Request | Response | Status | Errors |
|---|---|---|---|---|---|---|
| POST | `/api/v1/agent/ask` | any authenticated | `{question}` | `{question, answer, sources[<=3], grounded}` | 200 | 400 empty question, 401 |

Grounded example and no-answer example are reproduced exactly as specified
in the master prompt §14.6; see
[ai-retrieval-design.md](./ai-retrieval-design.md) for the retrieval
algorithm behind this endpoint.

## 7. Restricted Direct-Access Rule (FR-032, SEC-007)

> **Confirmed:** When a VIEWER requests `GET /api/v1/articles/{id}` for an
> article whose status is `DRAFT` or `ARCHIVED` (or `is_deleted=true`), the
> API returns **HTTP 404** ("Article not found") — not 403 — so that the
> response does not confirm the existence of restricted internal content.
> See [ADR-002-restricted-article-access.md](./decisions/ADR-002-restricted-article-access.md).
> The same 404-for-nonexistent-or-restricted behaviour applies to a VIEWER
> indirectly reaching a restricted article ID through any endpoint; EDITOR
> additionally receives 404 for `ARCHIVED` articles (outside their
> allowed status set) by the same rule, while ADMIN never receives this
> restriction.

## 8. Status Code Conventions

- 200 — successful read or update.
- 201 — successful creation.
- 400 — invalid input (schema/validation failure).
- 401 — missing, invalid, or expired token.
- 403 — authenticated but not permitted (role-based).
- 404 — resource does not exist, is soft-deleted, or is restricted from the
  caller's role (never distinguished from "truly absent").
- 409 — uniqueness conflict or invalid state transition.

## 9. Requirement Coverage

FR-001..FR-043 (all endpoint-facing functional requirements), SEC-003,
SEC-006, SEC-007, AI-001..AI-010 (agent endpoint contract).
