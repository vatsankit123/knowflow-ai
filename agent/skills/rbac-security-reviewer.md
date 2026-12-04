# Skill: rbac-security-reviewer

## Purpose

Independently verify that role-based access control (ADMIN, EDITOR,
VIEWER) is correctly and consistently enforced on the backend, matching
`design/security-design.md` and the permission rules in the master
specification.

## When to Use

During `/review`, after implementing or changing any authentication,
authorization, or article-visibility code (Phases 7, 9, 13), and whenever
a new endpoint is added.

## Inputs

- `design/security-design.md` (permission matrix, RBAC flow).
- `design/decisions/ADR-002-restricted-article-access.md` (404-vs-403
  rule).
- `specs/004-acceptance-criteria.md` (permission/visibility AC-### items).
- The actual route/dependency/service code for the area under review.

## Steps

1. Enumerate every protected endpoint and confirm it has a
   `Depends(get_current_user)` and, where role-restricted, a
   `Depends(require_role(...))` matching the permission matrix exactly
   (e.g., category mutation = ADMIN only; article create/edit/publish =
   ADMIN+EDITOR; archive/soft-delete = ADMIN only).
2. Confirm object-level visibility rules in services: VIEWER only sees
   PUBLISHED non-deleted articles; EDITOR sees DRAFT+PUBLISHED; ADMIN sees
   all non-deleted statuses.
3. Confirm a VIEWER or EDITOR requesting a restricted article directly by
   ID (DRAFT for VIEWER; ARCHIVED for VIEWER or EDITOR) receives HTTP 404,
   not 403 or 200 (ADR-002); confirm ADMIN can still access ARCHIVED
   articles directly.
4. Confirm list/search/filter endpoints intersect any caller-supplied
   `status` filter with the caller's allowed status set, never widening it.
5. Confirm version-history endpoints reject VIEWER with 403 (not 404 — this
   is a role-level, not object-level, restriction) and are accessible to
   ADMIN/EDITOR.
6. Confirm the Knowledge Agent endpoint never returns DRAFT/ARCHIVED/
   soft-deleted articles as sources, for any role.
7. Confirm no endpoint relies on a frontend-only check as its sole
   protection (inspect the backend route directly, independent of frontend
   code).
8. Report findings grouped by severity (Critical/High/Medium/Low); do not
   fix code during this skill's execution — pair with `/review`'s
   read-only discipline, or follow up with `/implement-task` for fixes.

## Outputs

- A permission-matrix verification table (endpoint × role × expected vs.
  actual behavior).
- A findings list for any mismatch, each tagged with the requirement ID it
  violates (e.g., FR-032, SEC-003, SEC-007).

## Restrictions

- Must check actual server-side code, not documentation or frontend
  behavior, as the source of truth for "what the system does".
- Must not mark a check as verified without reading the relevant code path.

## Validation Expectations

- Every row of the permission matrix in `design/security-design.md` has a
  corresponding passing test.
- Direct-access restricted-article tests (VIEWER/EDITOR → 404,
  ADMIN → 200) exist and pass.
