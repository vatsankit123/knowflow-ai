# Skill: acceptance-test-generator

## Purpose

Convert Given/When/Then acceptance criteria from
`specs/004-acceptance-criteria.md` into concrete, runnable Pytest tests,
without inventing or assuming results.

## When to Use

During `/implement-task`, alongside any feature whose acceptance criteria
are not yet covered by an automated test.

## Inputs

- `specs/004-acceptance-criteria.md` (AC-### items).
- `specs/002-functional-requirements.md` /
  `specs/003-non-functional-requirements.md` (the FR/SEC/AI IDs each AC
  references).
- `backend/app/tests/conftest.py` (isolated test-database fixtures,
  authenticated-client fixtures per role).

## Steps

1. Pick one acceptance criterion (or a small cohesive group) not yet
   covered.
2. Translate "Given" into test setup (seed data via fixtures/factories —
   e.g., create a DRAFT article as EDITOR).
3. Translate "When" into the actual HTTP call or service invocation under
   test, using the isolated test database/test client.
4. Translate "Then" into explicit assertions (status code, response body
   fields, database state) — assertions must check the exact behavior
   described, not a loosely related proxy.
5. Name the test function to include the AC ID, e.g.
   `def test_viewer_receives_404_for_draft_article_ac012():`.
6. Include both the positive path and at least one relevant negative path
   where the AC implies one (e.g., an authorized role succeeding and an
   unauthorized role being denied).
7. Run the test and report the actual pass/fail result — never claim a
   test passes without executing it in this session.

## Outputs

- New/updated test functions in the appropriate
  `backend/app/tests/test_*.py` file.
- An updated traceability-matrix row for the AC/requirement IDs now
  covered, with status reflecting the actual run result.

## Restrictions

- Every generated test must reference its AC ID (and the FR/SEC/AI IDs it
  validates) in the test name or an adjacent comment.
- Must use the isolated test database fixture — never the local
  development database.
- Must not report a test result that was not actually observed by running
  the test in this session.

## Validation Expectations

- `python -m pytest backend/app/tests -q -k "<new test name or marker>"`
  runs and its real output (pass/fail) is reported verbatim.
- Each AC covered by a new test has its traceability status updated to
  match the real result (`Passing` or `Failing`), never left stale.
