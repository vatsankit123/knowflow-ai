# KnowFlow AI — Frontend

React 19 + Vite single-page app (JavaScript, plain CSS) for the KnowFlow AI backend.
It talks to the real API; there is no mocked data.

## Run

```powershell
cd frontend
npm install
npm run dev        # http://localhost:5173 (start the backend first)
npm run lint
npm run build
```

The API base URL defaults to `http://localhost:8000/api/v1`. Override it with
`VITE_API_BASE_URL` in `frontend/.env` (see `.env.example`).

## Routes

| Route | Page | Who sees it |
|---|---|---|
| `/login` | Login (demo quick-fill buttons in development builds only) | everyone |
| `/articles` | List with search, category/tag/status filters, pagination | signed in |
| `/articles/:id` | Detail with role-based actions | signed in |
| `/articles/new`, `/articles/:id/edit` | Create / edit form (Save draft, Publish) | ADMIN, EDITOR |
| `/articles/:id/versions` | Version list and read-only snapshots | ADMIN, EDITOR |
| `/categories` | Create, edit, deactivate | ADMIN |
| `/ask-ai` | Knowledge Agent question and cited sources | signed in |

Role-based hiding of buttons and routes is **cosmetic**. The backend enforces
every permission, so bypassing the UI gains nothing.

## Structure

```
src/
  api/        client.js (Axios + bearer interceptor, error helper), endpoints.js
  auth/       AuthProvider, useAuth hook (token in localStorage, ADR-004)
  routes/     ProtectedRoute
  pages/      one file per route
  components/ NavBar, AppLayout, Feedback (spinner, errors, badges), MarkdownLite
  hooks/      useApiData (loading / error / reload)
  styles/     base.css, layout.css, components.css
  utils/      date, tag and preview helpers
```

Article content is rendered by `MarkdownLite`, which builds React elements and
never injects raw HTML. The auth token and Authorization header are never logged.
