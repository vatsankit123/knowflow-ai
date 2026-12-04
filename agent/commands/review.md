# /review — Command Guide

**Status:** Markdown command guide (equivalent) — see note in
[specify.md](./specify.md) about native slash-command availability.

## Purpose

Perform an **independent, review-only** pass over implemented code, looking
for specification mismatches and security/quality issues — without
silently fixing anything found.

## When to Use

After one or more tasks are implemented, typically before Phase 13
(Integration and Quality) sign-off, or whenever the human director requests
a focused review.

## Inputs

- Implemented backend/frontend code.
- `specs/*`, `design/*`, and the relevant `tasks/TASK-###-*.md` file(s).
- `agent/skills/rbac-security-reviewer.md` and
  `agent/skills/grounded-retrieval-builder.md` as reference checklists when
  the review touches permissions or retrieval.

## Steps

1. Re-read the specification and design documents relevant to the code
   under review.
2. Inspect the actual implementation (routes, services, repositories,
   models, retrieval code, frontend route guards).
3. Check specifically for:
   - Specification mismatches (behavior not matching an FR/NFR/SEC/AI ID).
   - Incorrect or missing role permission checks.
   - Viewer (or disallowed-role) access to restricted content.
   - Restricted (DRAFT/ARCHIVED/soft-deleted) content reachable from AI
     retrieval.
   - Missing or incorrect transaction boundaries (e.g., version snapshot +
     article update not atomic).
   - Hardcoded AI answers or answer maps.
   - Secret leakage (logs, responses, committed files).
   - Missing tests for important behavior.
   - Incorrect HTTP status codes vs. the API design.
   - Unnecessary complexity/infrastructure not called for by the design.
4. Group every finding by severity: **Critical**, **High**, **Medium**,
   **Low**.
5. Do **not** edit code during a review-only pass — findings only.
6. Present findings (and, if requested separately, record them in
   `evidence/review-report.md`).

## Expected Outputs

- A findings list grouped by severity, each referencing the affected
  file(s) and the requirement/design item violated (if any).

## Restrictions

- No silent code edits during this command — review is read-only.
- No invented findings; only report what is actually observed in code.

## Validation Expectations

- Every Critical/High finding references a concrete file/line and a
  requirement or design rule it violates.
- The review explicitly states if no issues were found in a checked area,
  rather than omitting that area.
