# TASK-008 — Frontend

## 1. Task ID and Title

TASK-008 — React + Vite Frontend (all required routes and pages)

## 2. Objective

Build the React/Vite single-page application covering login, protected
routing, navigation, article list/detail/form, version history, category
management, and the Ask-AI page — consuming the backend API built in
TASK-003 through TASK-007, with usability-only (non-security) visibility
controls.

## 3. Requirement IDs

This task is a **consumer** of FR-001 through FR-043 (no new backend
requirement IDs are introduced). It directly implements ADR-004 (browser
`localStorage` token storage) and contributes to NFR-009 (five-minute
demoability).

## 4. Acceptance-Criteria IDs

This task makes the following already-backend-verified ACs demonstrable
end-to-end through the UI: AC-001 (login), AC-011/012/013 (visibility),
AC-017/018/019 (lifecycle), AC-022 (version history view), AC-025/028
(Ask-AI). No new AC IDs are introduced; backend enforcement (already
tested in TASK-003..007) remains the actual security boundary — the
frontend must never be relied upon as one (explicit reminder, not a new
rule).

## 5. Design-Document References

- Master brief §16 (Frontend Requirements) for exact page/field lists.
- `design/decisions/ADR-004-browser-token-storage.md`.
- `design/api-design.md` (full endpoint contract this UI consumes).

## 6. Dependencies

TASK-003 (auth), TASK-004 (categories), TASK-005 (articles), TASK-006
(versions), TASK-007 (agent) — the frontend consumes all of these APIs.

## 7. Inputs

The running backend from TASK-001..007 (`http://localhost:8000` by
default) and its OpenAPI schema (`/docs`) as the contract reference.

## 8. Expected Outputs

- `npm run dev` serves the SPA; `npm run build` produces a production
  build with no errors.
- All required routes render and call the real backend (no mocked data).
- Role-based UI differences are cosmetic only; the backend remains the
  actual enforcement point.

## 9. Files Expected to be Created or Changed

```
frontend/package.json
frontend/vite.config.js
frontend/index.html
frontend/.eslintrc (or eslint.config.js)
frontend/src/main.jsx
frontend/src/App.jsx
frontend/src/api/client.js                 (Axios instance + bearer interceptor)
frontend/src/auth/AuthContext.jsx
frontend/src/routes/ProtectedRoute.jsx
frontend/src/pages/LoginPage.jsx
frontend/src/pages/ArticlesListPage.jsx
frontend/src/pages/ArticleDetailPage.jsx
frontend/src/pages/ArticleFormPage.jsx
frontend/src/pages/ArticleVersionsPage.jsx
frontend/src/pages/CategoriesPage.jsx
frontend/src/pages/AskAiPage.jsx
frontend/src/components/NavBar.jsx
frontend/src/styles/*.css
```

## 10. Detailed Implementation Steps

1. Scaffold Vite + React (JavaScript, not TypeScript) per
   `project-setup-info` conventions; install `react-router-dom`, `axios`.
2. `api/client.js`: Axios instance with a request interceptor attaching
   `Authorization: Bearer <token>` from `localStorage` (ADR-004).
3. `auth/AuthContext.jsx`: login/logout, current user state, token
   persistence; calls `POST /auth/login` then `GET /auth/me`.
4. `routes/ProtectedRoute.jsx`: redirects to `/login` if unauthenticated;
   optionally gates a route by role for UI convenience only (documented as
   non-security).
5. Implement the 8 required routes: `/login`, `/articles`,
   `/articles/:id`, `/articles/new`, `/articles/:id/edit`,
   `/articles/:id/versions`, `/categories`, `/ask-ai`.
6. `NavBar.jsx`: brand, Articles, Ask AI, Categories (ADMIN only, cosmetic
   gate), user name/role, Logout.
7. `LoginPage.jsx`: email/password form, dev-only demo-account quick-fill
   panel, redirect to `/articles` on success.
8. `ArticlesListPage.jsx`: search box, category/tag/status(ADMIN/EDITOR)
   filters, pagination controls, loading/error/empty states, Create
   Article button (ADMIN/EDITOR).
9. `ArticleFormPage.jsx`: title/category/tags/content/change_summary
   fields, Save Draft / Publish / Cancel, inline validation messages.
10. `ArticleDetailPage.jsx`: full content, metadata, Edit/Version-
    history/Archive actions gated cosmetically by role, Back action.
11. `ArticleVersionsPage.jsx`: version list (number, changed by, date,
    summary, previous title/status), "view snapshot" detail, no diff UI.
12. `CategoriesPage.jsx`: list/create/edit/deactivate, ADMIN-only actions
    shown.
13. `AskAiPage.jsx`: question input, Ask button, loading state, grounded
    indicator, source cards (title/excerpt/score/"View Full Article"
    link), and the exact specified no-result message.
14. Add `eslint` config and a `npm run build` script; keep styling simple
    and responsive (no heavy UI framework), per constraints.

## 11. Required Tests

Automated frontend tests are not mandated by the master brief (backend
testing is the required automated layer); this task's verification is:

- `npm run lint` — zero errors.
- `npm run build` — succeeds.
- Manual walkthrough of the 10-step success journey from
  `specs/001-project-intent.md` §5, performed and reported honestly
  (pass/fail per step).

## 12. Validation Commands

```powershell
cd frontend
npm install
npm run lint
npm run build
.\..\agent\hooks\verify-frontend.ps1
```

## 13. Required Skills

None of the four backend-focused skills apply directly; this task follows
the frontend requirements in the master brief and `design/api-design.md`
as its primary reference instead.

## 14. Out-of-Scope Items

- Rich-text/WYSIWYG editing (content is plain text/simple markdown).
- Visual diffing for version history.
- Secure HTTP-only cookie token storage (documented ADR-004 production
  alternative, not implemented here).
- TypeScript (explicitly JavaScript only, per constraints).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Frontend role gating mistaken for real security | Explicitly documented in this task and `AGENTS.md`/`CLAUDE.md`: backend enforcement (already tested) is the real boundary; frontend gating is cosmetic only. |
| Axios interceptor leaks token to console/logs | No `console.log` of the token or Authorization header; reviewed during `/review`. |
| CORS misconfiguration blocks frontend-backend calls | `CORS_ALLOWED_ORIGIN` in backend `.env` matches the Vite dev server origin (`http://localhost:5173` by default). |

## 16. Definition of Done

- All 8 required routes implemented and manually walked through
  successfully against the real backend.
- `npm run lint` and `npm run build` pass.
- No security logic implemented only in the frontend without backend
  backing (spot-checked against TASK-003..007's already-tested
  enforcement).

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-009 until the human director approves.
