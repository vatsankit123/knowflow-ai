# /specify — Command Guide

**Status:** Markdown command guide (equivalent). Native Claude/Copilot
slash-command support was not confirmed available in this VS Code
integration; this file is the approved, honestly-labeled equivalent workflow
and is invoked by the human directing the agent to "follow `/specify`".

## Purpose

Turn an approved project intent into requirements, assumptions, acceptance
criteria, and a traceability matrix — **without writing application code**.

## When to Use

At the start of a new specification pass, or when adding a new feature area
that needs its own requirement IDs before design/implementation begins.

## Inputs

- `specs/001-project-intent.md` (or the relevant approved intent section).
- Any new business context provided by the human director for this pass.

## Steps

1. Read the approved project intent in full.
2. Derive functional requirements (`FR-###`), assigning stable, sequential
   IDs grouped by feature area (never renumber previously approved IDs).
3. Derive non-functional requirements (`NFR-###`) and security requirements
   (`SEC-###`); derive AI-grounding requirements (`AI-###`) if the feature
   touches the Knowledge Agent.
4. Record assumptions and explicit out-of-scope items.
5. Convert key requirements into acceptance criteria (`AC-###`) in
   Given/When/Then form, each referencing the requirement ID(s) it
   validates.
6. Update/extend the requirement traceability matrix, mapping each
   requirement ID to an (anticipated or existing) design component, task
   ID, test ID, and validation status.
7. Do **not** create or edit backend/frontend application code during this
   command.
8. Report gaps, ambiguities, and decisions that require human approval.
9. Stop and wait for approval before `/design`.

## Expected Outputs

- New/updated files under `specs/`.
- A clear list of new requirement IDs introduced.
- A list of open questions/gaps requiring human approval.

## Restrictions

- No application code, dependency installs, or database initialization.
- No silent renumbering or deletion of previously approved requirement IDs.
- No invented requirements not traceable to the business intent or an
  explicit human instruction.

## Validation Expectations

- Every new requirement has a unique, correctly formatted ID.
- Every acceptance criterion references at least one requirement ID.
- The traceability matrix has a row (or updated row) for every new/changed
  requirement ID.
