# /plan-task — Command Guide

**Status:** Markdown command guide (equivalent) — see note in
[specify.md](./specify.md) about native slash-command availability.

## Purpose

Create exactly **one** implementation task file that is small enough to
implement, test, and validate as a single approved unit of work — without
implementing it.

## When to Use

After design is approved, before implementation of a given feature area
begins (e.g., once per `TASK-###` in the `tasks/` plan).

## Inputs

- Approved `specs/*` and `design/*` files relevant to the task's scope.
- The existing `tasks/` directory (to keep IDs sequential and avoid
  duplicate scope across tasks).

## Steps

1. Identify the single feature slice this task covers (e.g., "categories
   module" or "AI retrieval").
2. Write a new `tasks/TASK-###-<slug>.md` file containing:
   - Task ID and title
   - Objective
   - Requirement IDs (FR/NFR/SEC/AI) covered
   - Acceptance-criteria IDs covered
   - Design references (specific `design/*.md` sections/files)
   - Dependencies on other tasks
   - Inputs
   - Expected outputs
   - Files expected to change
   - Step-by-step implementation steps
   - Required tests (with planned test IDs/names)
   - Validation commands to run (referencing `agent/hooks/*.ps1`)
   - Out-of-scope items
   - Risks
   - Definition of done
   - Human-approval checkpoint
3. Do **not** implement the task's code during this command.
4. Stop and wait for approval before `/implement-task`.

## Expected Outputs

- Exactly one new/updated `tasks/TASK-###-*.md` file.

## Restrictions

- No application code, dependency installs, or database initialization.
- A task must not silently expand scope beyond one coherent feature slice.

## Validation Expectations

- The task file contains every required section listed above.
- Every requirement ID referenced in the task actually exists in `specs/`.
- Every design reference actually exists in `design/`.
