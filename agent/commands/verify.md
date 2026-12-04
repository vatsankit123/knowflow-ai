# /verify — Command Guide

**Status:** Markdown command guide (equivalent) — see note in
[specify.md](./specify.md) about native slash-command availability.

## Purpose

Run the full, objective validation suite and produce honest evidence of
pass/fail status — this command never reports success for a check that
failed or was skipped.

## When to Use

At task-completion boundaries, before requesting human approval for a
phase, and always before Phase 13 (Integration and Quality) sign-off.

## Inputs

- `agent/hooks/verify-backend.ps1`
- `agent/hooks/verify-frontend.ps1`
- `agent/hooks/verify-repository.ps1`
- The demo flow described in `docs/demo-script.md` (once authored).

## Steps

1. Run backend formatting check: `python -m ruff format --check backend`.
2. Run backend linting: `python -m ruff check backend`.
3. Run backend tests: `python -m pytest backend/app/tests -q`.
4. Run frontend linting: `npm run lint` (from `frontend/`).
5. Run frontend build: `npm run build` (from `frontend/`).
6. Run the security-sensitive acceptance tests specifically (permission and
   visibility tests referenced in `specs/004-acceptance-criteria.md`).
7. Run the grounded-retrieval tests (AI-001..AI-010 coverage).
8. Manually walk the demo flow (or the automated equivalent, if one
   exists) to confirm the end-to-end success journey still works.
9. Record the outcome of every step — pass or fail, with actual command
   output summaries — in `evidence/validation-report.md`.
10. If any required check fails, the overall report must state **FAIL**,
    not a partial/soft success.

## Expected Outputs

- `evidence/validation-report.md` updated with this run's results.
- A clear PASS/FAIL verdict per check and an overall verdict.

## Restrictions

- Never report a check as passing without having actually executed it in
  this session.
- Never silently exclude a required check from the report.

## Validation Expectations

- All scripts in `agent/hooks/` exit non-zero on failure, and `/verify`
  surfaces that non-zero result rather than suppressing it.
- `evidence/validation-report.md` is updated every time `/verify` runs, not
  just the first time.
