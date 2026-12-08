# Architecture (summary)

Condensed from [`design/architecture.md`](../design/architecture.md); that file
and [ADR-001](../design/decisions/ADR-001-modular-monolith.md) remain the
approved source.

KnowFlow AI is a **modular monolith**: one FastAPI process, one SQLite file and
one React single-page app. Layers inside the backend keep responsibilities
separate without the cost of microservices.

```mermaid
flowchart LR
    subgraph Client["Browser: React + Vite SPA"]
        UI["Pages and components"]
        AX["Axios client + bearer interceptor"]
    end
    subgraph Backend["FastAPI (one process)"]
        R["api/routes"]
        D["api/dependencies: get_current_user, require_role"]
        S["services: auth, category, article, version, retrieval, agent"]
        P["repositories"]
        M["models (SQLAlchemy)"]
        C["core: config, security, logging, exceptions"]
    end
    DB[("SQLite")]
    UI --> AX --> R
    R --> D
    R --> S
    S --> P --> M --> DB
    S --> C
    D --> C
```

## Layer rules

| Layer | Does | Does not |
|---|---|---|
| `api/routes` | Parse the request, call a service, map the result to HTTP | Business rules or database queries |
| `api/dependencies` | Validate the JWT, resolve the user, role guards | Feature logic |
| `services` | Business rules, visibility, transactions, version snapshots, retrieval | Build HTTP responses |
| `repositories` | Queries, filtering, pagination | Permission checks |
| `models` / `schemas` | ORM entities / request-response contracts | Import services or routes |

## Request path (write)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant R as Route
    participant D as Dependency
    participant S as Service
    participant DB as SQLite
    FE->>R: HTTP request + Bearer token
    R->>D: get_current_user, require_role
    D-->>R: user, or 401 / 403
    R->>S: call service
    S->>DB: one transaction (snapshot + change)
    DB-->>S: rows
    S-->>R: result or domain error
    R-->>FE: JSON response or standard error
```

## Article lifecycle and retrieval

```mermaid
flowchart TD
    A["Create article: DRAFT"] --> B["Publish"]
    B --> C["PUBLISHED: indexed for the Knowledge Agent"]
    C -->|"edit: previous version saved"| C
    C -->|"ADMIN archives"| E["ARCHIVED: removed from index"]
    C -->|"ADMIN soft-deletes"| F["Hidden everywhere"]
    E -->|"ADMIN soft-deletes"| F
```

## Frontend

`frontend/src` is organised as `api/` (Axios client and endpoint wrappers),
`auth/` (provider, hook), `routes/` (ProtectedRoute), `pages/` (the eight
routes), `components/` and `styles/`. Role-based buttons and route gates are
cosmetic; the backend is the security boundary.

## Cross-cutting

Configuration comes from environment variables (`core/config.py`); logging uses
the standard library and never records secrets; domain exceptions map to
standard error JSON in `main.py`; CORS allows exactly one configured origin.
