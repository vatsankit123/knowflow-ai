# Security Design

Status: Draft — pending human approval
Related: [specs/003-non-functional-requirements.md](../specs/003-non-functional-requirements.md)
(SEC-001..SEC-009), [api-design.md](./api-design.md)

## 1. Authentication Flow (JWT) — FR-001..FR-005, SEC-001, SEC-002

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant Auth as POST /auth/login
    participant Svc as auth_service
    participant Sec as core/security.py
    participant DB as users table

    FE->>Auth: {email, password}
    Auth->>Svc: authenticate(email, password)
    Svc->>DB: SELECT user WHERE email=?
    DB-->>Svc: user row (password_hash) or none
    alt user missing or inactive or password mismatch
        Svc->>Sec: verify_password(password, hash) [if user found]
        Sec-->>Svc: False
        Svc-->>Auth: AuthenticationError
        Auth-->>FE: 401 generic "invalid credentials"
    else valid
        Svc->>Sec: verify_password(password, hash) == True
        Svc->>Sec: create_access_token(user.id, user.role, exp)
        Sec-->>Svc: signed JWT
        Svc-->>Auth: token + user
        Auth-->>FE: 200 {access_token, token_type, user}
    end

    Note over FE: Frontend stores token (see ADR-004) and attaches<br/>Authorization: Bearer <token> to subsequent requests.

    FE->>Auth: GET /auth/me (Bearer token)
    Auth->>Sec: decode_token(token)
    alt invalid/expired
        Sec-->>Auth: raises
        Auth-->>FE: 401
    else valid
        Sec-->>Auth: {user_id, role}
        Auth-->>FE: 200 current user
    end
```

Rules:

- Passwords hashed with pwdlib (bcrypt backend); verified via
  constant-time comparison (SEC-001). Plaintext password is never
  persisted or logged (only "login succeeded/failed" events are logged,
  never the password or hash — NFR-007, SEC-008).
- JWT payload contains `sub` (user id), `role`, `exp`. Expiry is
  configurable via `ACCESS_TOKEN_EXPIRE_MINUTES` env var (SEC-002).
- Login failures (bad password, unknown email, inactive user) all return
  the **same** HTTP 401 + generic message, to avoid user-enumeration.

## 2. Backend RBAC Enforcement — FR-006..FR-008, SEC-003

```mermaid
flowchart TD
    A[Incoming request] --> B[get_current_user dependency<br/>decodes JWT, loads user]
    B -->|no/invalid/expired token| C[401 Unauthorized]
    B -->|valid| D[require_role(allowed_roles) dependency]
    D -->|role not in allowed_roles| E[403 Forbidden]
    D -->|role allowed| F[Route calls service]
    F --> G[Service applies additional<br/>object-level rules e.g. visibility]
    G -->|restricted object for this role| H[404 Not Found<br/>see ADR-002]
    G -->|permitted| I[200/201 success]
```

- `api/dependencies.py` provides `get_current_user` (authentication) and a
  `require_role(*roles)` factory (coarse-grained authorization), used as
  FastAPI `Depends(...)` on every protected route — never only on the
  frontend (SEC-003).
- Fine-grained, object-level rules (e.g., "VIEWER cannot see this specific
  DRAFT article") are enforced **inside services**, not routes, because
  they depend on both the caller's role and the resource's state
  (`core/permissions.py` centralizes the role→action matrix used by both
  dependencies and services, avoiding duplicated logic).

### 2.1 Permission Matrix (summary; authoritative text in spec §8)

| Action | ADMIN | EDITOR | VIEWER |
|---|---|---|---|
| Create/edit article | ✅ | ✅ | ❌ |
| Publish article | ✅ | ✅ | ❌ |
| Archive / soft-delete article | ✅ | ❌ | ❌ |
| View DRAFT articles | ✅ | ✅ | ❌ (404) |
| View ARCHIVED articles | ✅ | ❌ (404) | ❌ (404) |
| View version history | ✅ | ✅ | ❌ (403) |
| Manage categories | ✅ | ❌ (403) | ❌ (403) |
| Ask Knowledge Agent | ✅ | ✅ | ✅ |

## 3. Secret Management — SEC-004

- `core/config.py` loads `JWT_SECRET_KEY`, `DATABASE_URL`,
  `CORS_ALLOWED_ORIGIN`, `ACCESS_TOKEN_EXPIRE_MINUTES`,
  `AI_SIMILARITY_THRESHOLD`, `LLM_ENABLED`, `LLM_API_KEY` (optional) from
  environment variables via Pydantic `BaseSettings`.
- `.env` is excluded via `.gitignore`; `.env.example` ships with
  placeholder values only (e.g., `JWT_SECRET_KEY=changeme-local-dev-secret`).
- No secret value is ever logged, returned in an API response, or
  committed to version control (validated by
  `agent/hooks/verify-repository.ps1` in the agentic-setup phase).

## 4. CORS — SEC-005

`main.py` configures `CORSMiddleware` with `allow_origins=[settings.CORS_ALLOWED_ORIGIN]`
(default `http://localhost:5173`), not `"*"`.

## 5. Safe Error Handling — SEC-006

- Domain exceptions (`NotFoundError`, `ForbiddenError`, `ConflictError`,
  `ValidationError`, `InvalidTransitionError`) are raised from services and
  translated to HTTP responses by a single global exception handler
  registered in `main.py`.
- Any unexpected/unhandled exception is caught by a catch-all handler that
  logs the real exception server-side (for developer diagnosis) and
  returns a generic `500 {"error": {"code": "INTERNAL_ERROR", "message":
  "An unexpected error occurred."}}` to the client — never a raw traceback,
  file path, or SQL text.

## 6. No Sensitive Logging — SEC-008

Logging guidelines enforced in code review:

- Log **events and identifiers** (e.g., `user_id`, `article_id`,
  `status_from -> status_to`), never passwords, hashes, JWTs, or full
  article `content`.
- AI query logs record question **length** and **elapsed time**, not
  necessarily the full question text verbatim if it may contain sensitive
  internal detail — at minimum, never log retrieved article full text.

## 7. Test-Database Isolation — SEC-009

`backend/app/tests/conftest.py` provides a Pytest fixture that creates a
fresh SQLite database (temp file or `sqlite:///:memory:` with
`StaticPool`), runs `Base.metadata.create_all()`, yields a session/test
client overriding the `get_db` dependency, and tears the database down
after each test module/session — the local `backend/data/knowflow.db` file
used for manual demos is never touched by automated tests.

## 8. Requirement Coverage

SEC-001..SEC-009, FR-001..FR-008, NFR-002, NFR-007.
