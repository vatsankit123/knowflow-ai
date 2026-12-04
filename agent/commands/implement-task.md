# /implement-task — Command Guide

**Status:** Markdown command guide (equivalent) — see note in
[specify.md](./specify.md) about native slash-command availability.

## Purpose

Implement exactly one approved task, with tests, and report honest results
— this is the only command that produces application code.

## When to Use

After a task has been planned (`/plan-task`) and explicitly approved by the
human director.

## Inputs

- [AGENTS.md](../../AGENTS.md)
- [CLAUDE.md](../../CLAUDE.md)
- The assigned `tasks/TASK-###-*.md` file.
- Referenced `specs/*` and `design/*` files.
- Existing code in the areas the task touches.

## Steps

1. Read `AGENTS.md`, then `CLAUDE.md`.
2. Read the assigned task file in full.
3. Read every specification and design file the task references.
4. Inspect existing code before editing (read before write).
5. Implement only the scope defined in the task's "files expected to
   change" and "implementation steps" sections.
6. Add the required tests alongside the functionality, referencing
   requirement/acceptance-criteria IDs.
7. Run the validation commands listed in the task
   (`agent/hooks/verify-backend.ps1` and/or `verify-frontend.ps1` and/or
   `verify-repository.ps1`, plus targeted `pytest`/`npm` commands as
   needed).
8. Update `specs/006-requirement-traceability.md` validation statuses to
   reflect only what was actually run and observed.
9. Report results per the format in `AGENTS.md` §4 (files created/changed,
   decisions, commands executed, actual results, failures, limitations,
   traceability updates, next proposed task).
10. Stop at the task's human-approval checkpoint.

## Expected Outputs

- Code/tests for the single assigned task's scope only.
- An honest status report (including any failures) in the chat response.
- Updated traceability statuses.

## Restrictions

- Only implement the assigned task's scope — no drive-by refactors or
  unrelated endpoint additions.
- No placeholder/mock logic left in code presented as done.
- No claiming a validation command passed without actually running it.

## Validation Expectations

- All tests added for this task pass when the relevant validation script is
  run.
- No regression in previously passing tests (full suite run where
  practical).
- Report explicitly states pass/fail counts, not just "tests added".
