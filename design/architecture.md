# Architecture Design

Status: Draft — pending human approval
Related: [specs/002-functional-requirements.md](../specs/002-functional-requirements.md),
[specs/003-non-functional-requirements.md](../specs/003-non-functional-requirements.md),
[ADR-001-modular-monolith.md](./decisions/ADR-001-modular-monolith.md)

## 1. Architectural Style

KnowFlow AI is a **modular monolith** (NFR-001, NFR-004, ADR-001): a single
FastAPI application process, a single SQLite database file, and a single
React/Vite single-page frontend. Internally the backend is organized into
clearly separated layers/modules so that responsibilities stay isolated
without the operational overhead of microservices (explicitly excluded by
the project intent and NFR-010).

```mermaid
flowchart LR
    subgraph Client["Browser (React + Vite SPA)"]
        UI[React Components / Pages]
        AxiosClient[Axios client + bearer interceptor]
    end

    subgraph Backend["FastAPI Application (single process)"]
        Routes[api/routes<br/>auth, categories, articles, versions, agent]
        Deps[api/dependencies<br/>get_current_user, require_role]
        Services[services<br/>auth, category, article, version, retrieval, agent]
        Repos[repositories<br/>user, category, article, version]
        Models[models<br/>SQLAlchemy ORM]
        Core[core<br/>config, security, permissions, logging, exceptions]
    end

    DB[(SQLite<br/>backend/data/knowflow.db)]

    UI --> AxiosClient --> Routes
    Routes --> Deps
    Routes --> Services
    Services --> Repos
    Repos --> Models
    Models --> DB
    Services --> Core
    Deps --> Core
```

## 2. Module Boundaries

| Module | Responsibility | Must NOT do |
|---|---|---|
| `api/routes/*` | HTTP concerns only: parse request, call a service method, map result/exception to an HTTP response. | Must not contain business rules, direct DB queries, or direct ORM session usage (NFR-004). |
| `api/dependencies.py` | Extract/validate JWT, resolve current user, expose `require_role(...)` guards (FR-006, SEC-003). | Must not implement feature-specific business logic. |
| `services/*` | Business rules: status-transition validation, permission-aware visibility filtering, transaction boundaries, version snapshotting, retrieval orchestration. | Must not build HTTP responses or import FastAPI `Request`/`Response` types. |
| `repositories/*` | Data access: CRUD queries, filtering, pagination, joins — built on SQLAlchemy sessions. | Must not contain role/permission checks or HTTP-facing logic. |
| `models/*` | SQLAlchemy ORM entities, enums, relationships. | Must not import services or routes (prevents circular imports). |
| `schemas/*` | Pydantic request/response contracts, validation rules. | Must not contain persistence logic. |
| `core/security.py` | Password hashing, JWT encode/decode. | Must not log secrets or plaintext passwords (SEC-008). |
| `core/permissions.py` | Role → allowed-action mapping used by services/dependencies. | — |
| `services/retrieval_service.py` + `services/agent_service.py` | TF-IDF indexing/search and question-answering orchestration (AI-001..AI-010). | Must not mutate article state (AI-006, read-only). |

This separation keeps a direct line from each requirement to a single
module, which is what the traceability matrix (006) maps against.

## 3. Request Lifecycle (Typical Write Path)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant R as Route (api/routes)
    participant D as Dependency (api/dependencies)
    participant S as Service
    participant Repo as Repository
    participant DB as SQLite

    FE->>R: HTTP request + Bearer token
    R->>D: get_current_user(token)
    D-->>R: User (id, role) or 401
    R->>D: require_role([...]) 
    D-->>R: allow or 403
    R->>S: call service method(user, payload)
    S->>S: validate business rules
    S->>Repo: read/write operations (single transaction)
    Repo->>DB: SQL via SQLAlchemy session
    DB-->>Repo: rows
    Repo-->>S: entities
    S-->>R: result or domain exception
    R-->>FE: HTTP response (schema-serialized) or mapped error
```

## 4. Article Publication Flow (overview)

Full state-transition detail is in [database-design.md](./database-design.md)
and [api-design.md](./api-design.md). High-level flow (FR-019..FR-024,
FR-043):

```mermaid
flowchart TD
    A[Create Article] -->|status=DRAFT| B{Editor/Admin publishes?}
    B -- POST /articles/id/publish --> C[status=PUBLISHED<br/>published_by, published_at set]
    C --> D[RetrievalService.refresh_index]
    C -->|Admin archives| E{POST /articles/id/archive}
    E --> F[status=ARCHIVED<br/>archived_by, archived_at set]
    F --> G[RetrievalService.refresh_index<br/>article removed from index]
    C -->|Admin/Editor edits| H[version snapshot saved<br/>version_number++]
    H --> C
    F -. soft delete .-> I[is_deleted=true]
    I --> G
```

## 5. Cross-Cutting Concerns

- **Configuration** (`core/config.py`): environment-driven settings
  (database URL, JWT secret/expiry, CORS origin, similarity threshold,
  optional LLM flags) via Pydantic Settings — satisfies SEC-004, AI-010.
- **Logging** (`core/logging_config.py`): standard Python `logging`,
  configured once at startup; used by services for lifecycle/auth/retrieval
  events (NFR-007) without ever logging secrets or full article bodies
  (SEC-008).
- **Exceptions** (`core/exceptions.py`): domain exceptions (e.g.
  `NotFoundError`, `ForbiddenError`, `ConflictError`, `InvalidTransitionError`)
  mapped centrally to HTTP status codes by a global exception handler in
  `main.py`, so routes don't leak raw tracebacks (SEC-006).
- **CORS**: configured once in `main.py` from `core/config.py`, restricted to
  the local frontend origin (SEC-005).

## 6. Why Not Microservices

Per project intent and NFR-010, the two-day hackathon scope and five-minute
demo goal are best served by one deployable unit. See
[ADR-001-modular-monolith.md](./decisions/ADR-001-modular-monolith.md) for
the full trade-off analysis.

## 7. Requirement Coverage

This document primarily supports: NFR-001, NFR-004, NFR-010, FR-006..FR-008
(via module boundaries), FR-019..FR-024 and FR-043 (via the publication-flow
diagram). Detailed per-endpoint and per-table coverage is in the other
design documents.
