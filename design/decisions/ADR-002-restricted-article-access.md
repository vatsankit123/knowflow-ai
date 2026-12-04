# ADR-002 — Restricted Article Access Returns HTTP 404

Status: Accepted
Related: [api-design.md](../api-design.md), FR-032, SEC-007, AC-012, AC-013

## Context

A VIEWER (or, for ARCHIVED content, an EDITOR) may directly request a
specific article by ID via `GET /api/v1/articles/{id}` when that article is
DRAFT, ARCHIVED, or soft-deleted — content they are not permitted to see.
Two conventional choices exist for the response: HTTP 403 (Forbidden) or
HTTP 404 (Not Found).

## Decision

Return **HTTP 404** ("Article not found") for a restricted direct-access
request, identical to the response for a genuinely nonexistent article ID.

## Alternatives Considered

1. **HTTP 403 Forbidden** — rejected: a 403 response confirms to the caller
   that an article with that ID *exists* but is simply off-limits. This
   leaks the existence/presence of internal (draft or archived) content to
   a user who should not be aware of it at all — an information-disclosure
   risk (SEC-007).
2. **HTTP 404 Not Found** — **chosen**: makes "doesn't exist" and "exists
   but you can't see it" indistinguishable from the caller's point of view,
   which is the safer default for internal knowledge-base content.

## Consequences

- Positive: closes a content-enumeration side channel; consistent with
  common security guidance for access-controlled resources.
- Negative: slightly less helpful error messaging for legitimate users who
  mistype an ID vs. those hitting a real permission boundary — acceptable
  trade-off for an internal tool, and the frontend can still show a
  friendly "not found" state either way.
- Applies uniformly: VIEWER → 404 for DRAFT/ARCHIVED/deleted; EDITOR → 404
  for ARCHIVED (outside their allowed status set) and deleted; ADMIN is
  never restricted by status for non-deleted articles.
- Listing/search/filter endpoints already exclude restricted articles at
  the query level (database-design.md §4), so this rule only matters for
  direct single-resource access by ID.
