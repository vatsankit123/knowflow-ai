# 003 — Non-Functional and Security Requirements

Status: Draft — pending human approval
Related: [002-functional-requirements.md](./002-functional-requirements.md)

Identifier formats: `NFR-###` for non-functional requirements, `SEC-###` for
security requirements, `AI-###` for AI-grounding requirements.

## Non-Functional Requirements

- **NFR-001 (Local execution)** — The entire application (backend,
  frontend, database) shall run on a single local developer machine with no
  required external network services.
- **NFR-002 (Security)** — The application shall apply the security
  requirements in this document across all endpoints by default (see
  SEC-001..SEC-009).
- **NFR-003 (Reliability)** — Article updates and version-history snapshots
  shall be transactional: a failed update must not leave a partial version
  record or an inconsistent article state.
- **NFR-004 (Maintainability)** — The backend shall use a layered structure
  (routes → services → repositories → models) so that business rules are
  not embedded directly in route handlers.
- **NFR-005 (Testability)** — The backend shall be covered by automated
  Pytest tests running against an isolated test database, independent of
  the local development database.
- **NFR-006 (Performance)** — For a small demo dataset (tens of articles),
  listing, search, and AI-retrieval operations shall respond within a few
  seconds on a typical developer laptop; no large-scale performance
  guarantees are required.
- **NFR-007 (Logging)** — The application shall use structured Python
  logging (not `print`) for startup, database initialization, authentication
  events, article lifecycle events, retrieval refresh, and AI query timing,
  without logging sensitive values (see SEC-008).
- **NFR-008 (Documentation)** — The repository shall include a README and
  supporting docs sufficient for a new developer to set up, run, and
  demonstrate the system without additional guidance.
- **NFR-009 (Five-minute presentation)** — The core success journey (draft →
  publish → search → ask AI → version → archive) shall be demonstrable
  end-to-end in under five minutes.
- **NFR-010 (Two-day implementation limit)** — Scope shall be constrained so
  the full implementation (Phases 5-14) is achievable in approximately two
  working days; features not meeting this constraint are deferred to future
  improvements.
- **NFR-011 (No mandatory paid AI service)** — The application shall operate
  fully, including grounded AI answers, using only local TF-IDF retrieval,
  with no paid LLM API key required.

## Security Requirements

- **SEC-001 (Password hashing)** — User passwords shall be stored only as
  salted hashes (pwdlib, or Passlib with bcrypt if compatibility is
  verified); plain-text passwords shall never be persisted or logged.
- **SEC-002 (JWT expiry)** — Access tokens shall be JWTs with a configured,
  finite expiry; expired tokens shall be rejected with HTTP 401.
- **SEC-003 (Backend authorization)** — Role checks shall be enforced on the
  backend for every protected endpoint; frontend-only checks shall never be
  relied on for security.
- **SEC-004 (Secret management)** — JWT signing secrets and other sensitive
  configuration shall be supplied via environment variables (`.env`,
  excluded from version control) and documented in `.env.example` with
  placeholder values only.
- **SEC-005 (CORS)** — The API shall restrict CORS to the known local
  frontend origin rather than allowing all origins.
- **SEC-006 (Safe error handling)** — API error responses shall never
  expose password hashes, JWT secrets, database file paths, or raw internal
  stack traces; a global exception handler shall translate unexpected
  errors into a generic safe response.
- **SEC-007 (Restricted-content protection)** — DRAFT, ARCHIVED, and
  soft-deleted articles shall never be exposed to a role not permitted to
  see them, and shall never be included in Knowledge Agent retrieval (see
  AI-001..AI-003, AI-007).
- **SEC-008 (No sensitive logging)** — Logs shall never contain plain-text
  passwords, password hashes, JWT token values, configured secrets, or full
  sensitive article content.
- **SEC-009 (Test-database isolation)** — Automated tests shall run against
  a temporary/isolated SQLite database created and torn down per test
  session, never against the local development database file.

## AI-Grounding Requirements

- **AI-001** — The Knowledge Agent retrieves only PUBLISHED, non-deleted
  articles.
- **AI-002** — The Knowledge Agent never retrieves DRAFT articles.
- **AI-003** — The Knowledge Agent never retrieves ARCHIVED articles.
- **AI-004** — Every grounded answer includes at least one source article.
- **AI-005** — Unsupported questions return `grounded=false` and an empty
  source list.
- **AI-006** — The Knowledge Agent has read-only access to article
  knowledge; it cannot create, edit, publish, archive, or delete articles.
- **AI-007** — Archiving or soft-deleting an article removes it from future
  retrieval.
- **AI-008** — The application must continue working without an LLM API
  key (local TF-IDF retrieval is the default, fully functional path).
- **AI-009** — The system must not use a hardcoded answer map; answers are
  derived at request time from retrieved article passages.
- **AI-010** — Similarity thresholds used to decide `grounded` vs.
  no-information responses must be configurable (e.g., via environment
  variable), not fixed in code.

---
Next: [004-acceptance-criteria.md](./004-acceptance-criteria.md)
