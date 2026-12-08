# KnowFlow AI — AI-Powered Internal Mini Wiki

An internal wiki where Admins and Editors maintain knowledge articles, and
everyone can search them or ask a **grounded Knowledge Agent** questions in
plain language. The agent answers only from published articles and always shows
its sources; if nothing relevant exists it says so instead of guessing.

> Status: all ten tasks are implemented. Final validation results are in
> [`evidence/validation-report.md`](evidence/validation-report.md) (99 backend
> tests passing, frontend lint and build passing, a 19-step browser walkthrough
> passing) and the independent review is in
> [`evidence/review-report.md`](evidence/review-report.md) (no Critical or High
> findings; three Medium items listed there).

## 1. Problem

Technical know-how is scattered across emails, chat threads, tickets and
personal notes. People waste time hunting for setup steps and troubleshooting
procedures, and keyword search misses answers phrased differently from the
source.

## 2. Solution

One lightweight wiki with a controlled article lifecycle (draft, published,
archived), role-based access, searchable content, version history, and a
retrieval-based Knowledge Agent that works locally with no paid AI service.

## 3. Features

- Login with JWT; three roles (ADMIN, EDITOR, VIEWER).
- Article create, edit, publish, archive and soft-delete, with categories and tags.
- Keyword search, category/tag/status filters, pagination.
- Version history: every edit, publish and archive stores the previous state in the
  same transaction as the change.
- Knowledge Agent (`Ask AI`): TF-IDF retrieval, grounded answers, up to three
  cited source articles, and an explicit "not found" response.
- React single-page frontend covering all of the above.

## 4. Roles and permissions

| Capability | ADMIN | EDITOR | VIEWER |
|---|:---:|:---:|:---:|
| Log in, view own profile | yes | yes | yes |
| List/read PUBLISHED articles | yes | yes | yes |
| See DRAFT articles | yes | yes | no (404) |
| See ARCHIVED articles | yes | no (404) | no (404) |
| Create / edit / publish articles | yes | yes | no (403) |
| Archive / soft-delete articles | yes | no (403) | no (403) |
| Manage categories | yes | no (403) | no (403) |
| View version history | yes | yes | no (403) |
| Ask the Knowledge Agent | yes | yes | yes |

Enforcement is on the backend. The frontend hides buttons only for convenience.

## 5. Article lifecycle

```mermaid
stateDiagram-v2
    [*] --> DRAFT: create
    DRAFT --> PUBLISHED: publish (ADMIN, EDITOR)
    PUBLISHED --> PUBLISHED: edit (previous version saved)
    PUBLISHED --> ARCHIVED: archive (ADMIN)
    DRAFT --> DRAFT: edit (previous version saved)
    ARCHIVED --> [*]
```

Soft-delete (ADMIN) can be applied to any article and hides it everywhere.
Archived articles cannot be edited or restored (restoration is out of scope).

## 6. Architecture

A modular monolith: one FastAPI process, one SQLite file, one React SPA. See
[`docs/architecture.md`](docs/architecture.md) for the diagram and module
boundaries, and [`design/architecture.md`](design/architecture.md) for the full
design.

```mermaid
flowchart LR
    SPA["React + Vite SPA"] -->|"Axios + Bearer token"| API["FastAPI routes"]
    API --> SVC["Services"]
    SVC --> REPO["Repositories"]
    REPO --> DB[("SQLite")]
    SVC --> RET["TF-IDF RetrievalService"]
```

## 7. Technology stack

- Backend: Python 3.11+, FastAPI, SQLAlchemy 2, Pydantic 2, PyJWT, Passlib/bcrypt,
  scikit-learn (TF-IDF), pytest, ruff.
- Frontend: React 19, Vite, React Router, Axios, ESLint. Plain CSS, no UI framework.
- Database: SQLite.

## 8. Main entities

`users`, `categories`, `articles`, `tags`, `article_tags`, `article_versions`.
Diagram and column details: [`docs/database-design.md`](docs/database-design.md).

## 9. Folder structure

```
knowflow-ai/
  backend/            FastAPI app (api, services, repositories, models, schemas, core, tests)
  frontend/           React + Vite SPA (src/api, auth, routes, pages, components, styles)
  specs/              Requirements, acceptance criteria, traceability matrix
  design/             Architecture, database, API, security, AI retrieval, ADRs
  tasks/              TASK-001 .. TASK-010 work orders
  agent/              Markdown commands, skills and validation scripts used while building
  evidence/           Development log, review report, validation report, requirement results
  docs/               Condensed architecture/database/API docs, demo script, presentation outline
```

## 10. Local installation

Prerequisites: Python 3.11+, Node.js 18+, Git. Commands are PowerShell-friendly.

```powershell
git clone https://github.com/Manjunath28/knowflow-ai.git
cd knowflow-ai

# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env      # then edit the values (see section 11)

# Frontend (new terminal)
cd frontend
npm install
```

On macOS/Linux use `source .venv/bin/activate` and `cp .env.example .env`.

## 11. Environment variables

Backend (`backend/.env`, see `backend/.env.example`):

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy URL | `sqlite:///./data/knowflow.db` |
| `JWT_SECRET_KEY` | Signs tokens. **Use a long random value (32+ bytes).** | `changeme-local-dev-secret` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime | `60` |
| `CORS_ALLOWED_ORIGIN` | Exact frontend origin | `http://localhost:5173` |
| `AI_SIMILARITY_THRESHOLD` | Minimum TF-IDF cosine score to count as grounded | `0.15` |
| `LLM_ENABLED`, `LLM_API_KEY` | Optional LLM augmentation; off by default and not required | `false` / empty |

Frontend (`frontend/.env`, optional, see `frontend/.env.example`):
`VITE_API_BASE_URL` (default `http://localhost:8000/api/v1`).

Never commit `.env` files.

## 12. Database initialization

```powershell
cd backend
python -m app.database.init_db
```

Tables are created with `Base.metadata.create_all()`. There are no migrations
(Alembic is out of scope).

## 13. Seed command

```powershell
cd backend
python -m app.database.seed
```

Idempotent: safe to run repeatedly. It creates three demo users, five
categories and five sample articles (three published, one draft, one archived).

## 14. Start the backend

```powershell
cd backend
python run.py          # http://127.0.0.1:8000
```

## 15. Start the frontend

```powershell
cd frontend
npm run dev            # http://localhost:5173
```

Start the backend first. Production build: `npm run build`.

## 16. Run the tests

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests -q

cd ..\frontend
npm run lint
npm run build
```

Or run the repository's validation scripts from the repo root:
`.\agent\hooks\verify-backend.ps1`, `.\agent\hooks\verify-frontend.ps1`,
`.\agent\hooks\verify-repository.ps1`.

Backend tests use an isolated temporary database and never touch your
development database.

## 17. Demo credentials (local demonstration only)

| Role | Email | Password |
|---|---|---|
| ADMIN | `admin@knowflow.local` | `AdminPass123!` |
| EDITOR | `editor@knowflow.local` | `EditorPass123!` |
| VIEWER | `viewer@knowflow.local` | `ViewerPass123!` |

These exist only after seeding and must never be used outside a local demo. The
login page shows one-click fill buttons for them in development builds only.

## 18. API documentation (Swagger)

With the backend running: <http://127.0.0.1:8000/docs> (OpenAPI JSON at
`/openapi.json`). A contract summary is in [`docs/api-overview.md`](docs/api-overview.md).

## 19. How the Knowledge Agent retrieves answers

1. On each question the service loads every article that is `PUBLISHED` and not
   soft-deleted. Nothing else is ever indexed.
2. Each article is split into chunks of up to 1000 characters (on blank lines and
   headings) and vectorized with TF-IDF (title plus chunk).
3. The question is vectorized the same way and ranked by cosine similarity.
4. Chunks scoring below `AI_SIMILARITY_THRESHOLD` are dropped. Of the rest, the best
   chunk per article is kept, top three articles.
5. If anything remains, the answer is those excerpts and `grounded` is `true`, with
   each source's title, excerpt, score and article link. If nothing remains, the
   response is `grounded: false` with the message "I could not find this information
   in the published knowledge base."

There is no keyword-to-answer map and no external AI call. The agent is read-only.
Design: [`design/ai-retrieval-design.md`](design/ai-retrieval-design.md), ADR-003.

## 20. Security decisions

- Passwords are stored as bcrypt hashes; tokens are HS256 JWTs with an expiry.
- All authorization is enforced on the backend (role guards on routes, visibility
  rules in services). The UI never acts as a security boundary.
- A VIEWER or EDITOR asking for a restricted article by id gets **404**, not 403, so
  its existence is not revealed (ADR-002).
- DRAFT, ARCHIVED and soft-deleted articles never enter retrieval.
- Errors use one safe shape and never expose stack traces; logs never contain
  passwords, hashes or tokens.
- CORS is limited to one configured origin; secrets come from environment variables.
- Tokens are kept in browser `localStorage` for the demo (ADR-004). A production
  system should use an HTTP-only cookie. Article content is rendered through React
  elements, never as raw HTML.

## 21. How this was built (agentic methodology)

The project followed specification-first phases: intent, specification, design,
agentic setup, task planning, then ten implementation tasks, each with explicit
human approval before the next. Specs and design are the source of truth, every
change traces to requirement IDs (`FR`, `NFR`, `SEC`, `AI`), and tests reference
acceptance criteria. Progress and decisions are recorded in
[`evidence/development-log.md`](evidence/development-log.md).

**Honest capability statement.** No native Claude Code hooks, slash commands, skills
or multi-agent platform were used. The Markdown files under `agent/` are documented
equivalents that the agent followed by hand. Tasks 1-7 were built with Claude Sonnet
inside VS Code. Tasks 8-10 (frontend, integration and quality, documentation) were
done in a Claude cloud workspace session working on a clone of this repository, with a
real browser and the real backend; the PowerShell scripts could not run there (no
PowerShell), so the same commands were run directly. See the validation report.

## 22. Commands, hooks and skills used

- `agent/commands/`: `specify`, `design`, `plan-task`, `implement-task`, `review`, `verify`
  (Markdown guides).
- `agent/skills/`: `fastapi-module-builder`, `rbac-security-reviewer`,
  `grounded-retrieval-builder`, `acceptance-test-generator` (Markdown checklists).
- `agent/hooks/`: `verify-backend.ps1`, `verify-frontend.ps1`, `verify-repository.ps1`
  (validation scripts run manually at task boundaries; see `agent/hooks/hooks.md`).
- Usage log: [`evidence/skills-usage.md`](evidence/skills-usage.md).

## 23. Known limitations

- SQLite and a single process; no migrations.
- The Knowledge Agent returns retrieved article text, not a synthesized answer, and
  uses lexical (TF-IDF) similarity, so paraphrases with no shared words can be missed.
- The retrieval index is rebuilt on every question and is not safe against heavy
  concurrent use (review finding M-1).
- The default JWT secret is weak if you skip `.env` (review finding M-2).
- Article lifecycle events are not logged (review finding M-3).
- Version history shows who changed an article as a user id, not a name.
- No rate limiting, no password reset, no user management screens, no restore from
  archive, no rich-text editor, no visual diff.
- No frontend unit tests; the frontend is verified by lint, build and a browser walkthrough.
- PowerShell validation scripts were not run in the final cloud session.

## 24. Future improvements

Embedding-based retrieval behind the existing `RetrievalService` interface; optional
LLM answer synthesis with citations; HTTP-only cookie sessions or enterprise SSO;
Alembic migrations and PostgreSQL; rate limiting; audit logging; user administration;
article restore and version diff; frontend component and end-to-end tests in CI.

## 25. Five-minute demo flow

A literal script is in [`docs/demo-script.md`](docs/demo-script.md). In short: Editor
drafts an article, Viewer cannot see it, Editor publishes, Viewer searches and opens
it, Viewer asks the agent and gets a cited answer, Editor edits and the old version is
kept, Admin archives, then Viewer and the agent can no longer reach it.

## 26. Further documentation

[`docs/architecture.md`](docs/architecture.md) ·
[`docs/database-design.md`](docs/database-design.md) ·
[`docs/api-overview.md`](docs/api-overview.md) ·
[`docs/demo-script.md`](docs/demo-script.md) ·
[`docs/presentation-outline.md`](docs/presentation-outline.md) ·
[`specs/`](specs) · [`design/`](design) · [`evidence/`](evidence)
