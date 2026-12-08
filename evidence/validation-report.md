# Validation Report

Produced by following `agent/commands/verify.md` for TASK-009.
**Date:** 2026-12-08 · **Environment:** Linux (cloud workspace), Python 3.13,
Node 22, Google Chrome (headless) · **Overall verdict: PASS**, with the
limitations listed in section 4.

Every result below was observed in this session; nothing is carried over from
earlier phases.

## 1. Automated checks

| # | Check | Command (run from) | Result |
|---|---|---|---|
| 1 | Backend formatting | `python -m ruff format --check .` (`backend/`) | **PASS** — all files formatted |
| 2 | Backend lint | `python -m ruff check .` (`backend/`) | **PASS** — "All checks passed!" |
| 3 | Backend tests (full suite, one run) | `python -m pytest app/tests -q` (`backend/`) | **PASS** — **99 passed**, 0 failed, 0 skipped |
| 4 | Frontend lint | `npm run lint` (`frontend/`) | **PASS** — zero errors, zero warnings |
| 5 | Frontend production build | `npm run build` (`frontend/`) | **PASS** — 104 modules, JS 347 kB (111 kB gzip), CSS 8.7 kB |
| 6 | Tracked-file hygiene (equivalent of `verify-repository.ps1`) | `git ls-files` filtered for `.env`, `*.db`, `venv`, `__pycache__`, `node_modules`, `dist/` | **PASS** — none tracked; `.gitignore` covers the required patterns |

Baseline before this work was 94 passing tests; TASK-009 added 5 (see section 3).

Test files in the final run: `test_health`, `test_auth`, `test_permissions`,
`test_categories`, `test_articles`, `test_versions`, `test_agent`,
`test_database`, `test_cors`, plus the new `test_journey`,
`test_error_handling` and `test_security_controls`.

## 2. End-to-end walkthrough (AC-032 and the 10-step journey)

An automated Chrome run (Playwright driving the real React app against the real
FastAPI backend and a freshly seeded throwaway SQLite database) executed the
journey from `specs/001-project-intent.md` §5. **19 of 19 steps passed on the
final clean run, with no browser console errors.**

| Journey step | Result |
|---|---|
| Unauthenticated visit to `/articles` redirects to `/login` | PASS |
| AC-002 wrong password shows an error and stays on the login page | PASS |
| 1. Editor logs in (AC-001); Create button shown, Categories link hidden | PASS |
| Editor drafts an article (inline validation, Save draft) | PASS |
| 2. Viewer cannot see or open the draft (AC-012, 404 per ADR-002) | PASS |
| Viewer is gated from versions/categories pages in the UI | PASS |
| 3. Editor publishes the article (AC-018) | PASS |
| 4. Viewer finds it by search and opens it (AC-011); no edit actions shown | PASS |
| 5-6. Viewer asks the Knowledge Agent: grounded answer with a source link (AC-025) | PASS |
| Unrelated question returns the exact no-information message (AC-028) | PASS |
| 7. Editor updates the article; previous version is preserved and viewable (AC-022) | PASS |
| 8. Admin archives the article (AC-019); Admin can still list ARCHIVED | PASS |
| 9. Viewer gets 404 and the Agent no longer retrieves it (AC-013, AC-027, AC-030) | PASS |
| Admin category management: create, validation, duplicate 409, deactivate (AC-004) | PASS |
| An invalid stored token is cleared and the user returns to `/login` | PASS |
| Layout renders at 390 px width | PASS |

The same journey is also an automated pytest, `test_journey.py::test_full_success_journey_ac032`
(passes), so AC-032 no longer depends on a manual run.

**History of this run (reported honestly):** the first two attempts did not pass
19/19. The first exposed a real frontend defect (after logout, the next person
to sign in was redirected to the previous user's page). It was fixed
(`AuthContext` now records why a session ended; `ProtectedRoute` only remembers
the page after an expiry, not after an explicit logout). The remaining failures
in that attempt were cascades from it plus one ambiguous test locator in my own
script. The final run is a clean rerun from a fresh database after the fix.

## 3. Gaps found and closed in this task

| Gap | Resolution |
|---|---|
| AC-032 had no automated test | Added `test_journey.py` (API-level journey) |
| SEC-006 (safe error responses) had no test | Added `test_error_handling.py` (2 tests) |
| SEC-001 (hashed passwords) and SEC-008 (no password in logs) had no direct test | Added `test_security_controls.py` (2 tests) |
| `@app.on_event("startup")` deprecation (deferred from TASK-006) | Replaced with a FastAPI `lifespan` handler; no behaviour change |

## 4. Not run / limitations

- **PowerShell hook scripts were not executed.** The workspace is Linux with no
  `pwsh`. I ran the same underlying commands directly (rows 1-6). The three
  `.ps1` scripts still need one run on the project's Windows machine.
- **The five-minute demo (NFR-009) was not timed by a person.** The automated
  walkthrough completes the journey, but a human presentation timing is still
  required.
- **Performance spot check (NFR-006):** 21 `POST /agent/ask` calls against the
  seeded dataset: median 6 ms, max 9 ms (local, SQLite, 3 seeded published articles).
- **Log review (SEC-008/NFR-007):** the backend log from the walkthrough
  (login, drafts, publish, asks, archive) contained no occurrences of
  "password", "bearer" or a JWT prefix. Code review of every `logger` call
  found only emails, user ids, lengths and timings.
- **Warnings in the pytest output** (153) are `InsecureKeyLengthWarning`: the
  default dev JWT secret is shorter than 32 bytes. See `review-report.md`, M-2.
- The frontend has no automated unit tests, by design (TASK-008 §11); its
  verification is lint, build and the browser walkthrough above.
