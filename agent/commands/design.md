# /design — Command Guide

**Status:** Markdown command guide (equivalent) — see note in
[specify.md](./specify.md) about native slash-command availability.

## Purpose

Translate approved specifications into architecture, database, API,
security, and AI-retrieval designs plus ADRs — **without writing
application code**.

## When to Use

After specification is approved, or when a new feature area needs design
before it can be task-planned and implemented.

## Inputs

- Approved files under `specs/` (especially the functional/non-functional
  requirements and acceptance criteria relevant to the design in question).
- Existing files under `design/` (to extend consistently, not contradict).

## Steps

1. Read the approved specifications relevant to the design scope.
2. Produce or update: `design/architecture.md`, `design/database-design.md`,
   `design/api-design.md`, `design/security-design.md`,
   `design/ai-retrieval-design.md` as applicable to the scope.
3. For any decision with real trade-offs (e.g., architecture style, access
   control model, retrieval backend, token storage), write or update an ADR
   under `design/decisions/` capturing context, decision, alternatives
   considered, and consequences.
4. Explicitly map each design section back to the requirement ID(s) it
   satisfies.
5. Confirm security-sensitive behaviors (e.g., restricted-content access
   codes, RBAC enforcement points) are stated unambiguously.
6. Do **not** create or edit backend/frontend application code during this
   command.
7. Stop and wait for approval before `/plan-task`.

## Expected Outputs

- New/updated files under `design/`, including any new/updated ADRs.
- A short summary mapping design components to requirement IDs.

## Restrictions

- No application code, dependency installs, or database initialization.
- No design decision that contradicts an approved requirement without
  flagging the conflict for human resolution first.

## Validation Expectations

- Every requirement area covered by this design pass has a design section
  referencing its requirement ID(s).
- Every non-trivial trade-off has a corresponding ADR.
- Diagrams (where required) are valid Mermaid and render without syntax
  errors.
