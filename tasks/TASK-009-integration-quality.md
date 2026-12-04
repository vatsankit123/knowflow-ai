# TASK-009 — Integration and Quality

## 1. Task ID and Title

TASK-009 — Full Integration Verification, Independent Review, and Quality
Evidence

## 2. Objective

Run the complete backend test suite and frontend lint/build together,
perform an independent RBAC/retrieval/acceptance-criteria review, verify
the end-to-end demo flow, fix any Critical/High findings, and produce the
three required evidence reports.

## 3. Requirement IDs

NFR-002, NFR-005, NFR-006, NFR-007, SEC-006, SEC-008; re-verifies (does not
newly implement) every requirement already covered by TASK-001..008.

## 4. Acceptance-Criteria IDs

AC-032 (full end-to-end success journey) — the only AC whose evidence is
produced primarily by this task; all other ACs are re-run here to confirm
no regression.

## 5. Design-Document References

All `design/*.md` files, as the baseline for the independent review.

## 6. Dependencies

TASK-001 through TASK-008 (everything must exist to integrate and review).

## 7. Inputs

The fully implemented backend and frontend from prior tasks.

## 8. Expected Outputs

- A single `/verify`-style run showing backend tests, frontend lint/build,
  and the demo flow all passing (or explicit, honest failure reporting).
- `evidence/review-report.md`, `evidence/validation-report.md`, and
  `evidence/requirement-results.md` created/updated.

## 9. Files Expected to be Created or Changed

```
evidence/review-report.md
evidence/validation-report.md
evidence/requirement-results.md
specs/006-requirement-traceability.md   (final status updates)
(plus any backend/frontend fix-up files needed to resolve Critical/High findings)
```

## 10. Detailed Implementation Steps

1. Run `agent/hooks/verify-backend.ps1` and `agent/hooks/verify-frontend.ps1`
   and record real output.
2. Apply `agent/skills/rbac-security-reviewer.md` across the whole backend
   (not just one module) — re-check the full permission matrix.
3. Apply `agent/skills/grounded-retrieval-builder.md` checklist end-to-end
   against the final `retrieval_service`/`agent_service` code.
4. Apply `agent/skills/acceptance-test-generator.md` to confirm every
   AC-### in `specs/004-acceptance-criteria.md` has at least one passing
   test; fill any gap found.
5. Follow `agent/commands/review.md` for an independent, read-only pass;
   record findings grouped Critical/High/Medium/Low in
   `evidence/review-report.md`.
6. Fix all Critical and High findings (follow-up `/implement-task`-style
   edits, still scoped and tested); re-run validation after each fix.
7. Manually (or via a scripted walkthrough) execute the 10-step success
   journey from `specs/001-project-intent.md` §5 and
   `specs/004-acceptance-criteria.md` AC-032; record pass/fail per step.
8. Write `evidence/validation-report.md` per `agent/commands/verify.md`
   (every check's actual PASS/FAIL, overall verdict).
9. Write `evidence/requirement-results.md`: one row per requirement ID
   (FR/NFR/SEC/AI) with final status (Passing/Failing/Not Applicable) and
   the test(s) that prove it.
10. Update `specs/006-requirement-traceability.md` Validation Status column
    to reflect real, final results (no longer `Not Started` where code now
    exists and tests have actually run).

## 11. Required Tests

Full existing suite: `test_health`, `test_auth`, `test_permissions`,
`test_categories`, `test_articles`, `test_versions`, `test_agent`,
`test_database` — all re-run together, not just individually.

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests -q

cd ..\frontend
npm run lint
npm run build

cd ..
.\agent\hooks\verify-backend.ps1
.\agent\hooks\verify-frontend.ps1
.\agent\hooks\verify-repository.ps1
```

## 13. Required Skills

- `agent/skills/rbac-security-reviewer.md`
- `agent/skills/grounded-retrieval-builder.md`
- `agent/skills/acceptance-test-generator.md`
- `agent/commands/review.md` and `agent/commands/verify.md` workflows.

## 14. Out-of-Scope Items

- New features not already specified (no scope expansion during
  integration/quality).
- Documentation/presentation content (TASK-010).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| A Critical/High finding requires touching multiple prior tasks' code | Fix is still scoped narrowly to the finding itself, re-tested, and logged in `evidence/review-report.md` + `evidence/development-log.md`. |
| Full-suite run reveals a regression invisible in per-module runs | This task explicitly re-runs the full suite together as its first step, specifically to catch this. |
| Pressure to mark statuses "Passing" without a real run | Explicitly forbidden by `AGENTS.md` — statuses only updated from actual observed results in this session. |

## 16. Definition of Done

- Full backend test suite passes; frontend lint/build pass.
- No unresolved Critical or High findings remain in
  `evidence/review-report.md`.
- `evidence/validation-report.md` and `evidence/requirement-results.md`
  exist and reflect real, current results.
- `specs/006-requirement-traceability.md` statuses are accurate and
  current.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-010 until the human director approves.
